package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strings"
	"syscall"
	"time"
	"unicode/utf16"
	"unsafe"
)

const (
	appTitle       = "SLAM and AutoNav Console"
	defaultDistro  = "Ubuntu-22.04"
	defaultPort    = 8000
	defaultRepoURL = "https://github.com/Leonhart999/slam-autonav-console.git"
	defaultCNProxy = "https://ghfast.top/"
)

type Config struct {
	Distro    string `json:"distro"`
	User      string `json:"user,omitempty"`
	Workspace string `json:"workspace"`
	Port      int    `json:"port"`
	UseCN     bool   `json:"use_cn"`
	RepoURL   string `json:"repo_url,omitempty"`
	Mirror    string `json:"mirror,omitempty"`
}

var (
	user32          = syscall.NewLazyDLL("user32.dll")
	procMessageBoxW = user32.NewProc("MessageBoxW")
)

const (
	mbOK              = 0x00000000
	mbYesNo           = 0x00000004
	mbIconError       = 0x00000010
	mbIconQuestion    = 0x00000020
	mbIconInformation = 0x00000040
	idYes             = 6
)

func messageBox(title, text string, flags uintptr) int {
	t, _ := syscall.UTF16PtrFromString(title)
	m, _ := syscall.UTF16PtrFromString(text)
	ret, _, _ := procMessageBoxW.Call(0, uintptr(unsafe.Pointer(m)), uintptr(unsafe.Pointer(t)), flags)
	return int(ret)
}

func configPath() string {
	dir, err := os.UserConfigDir()
	if err != nil || dir == "" {
		exe, _ := os.Executable()
		return filepath.Join(filepath.Dir(exe), "config.json")
	}
	return filepath.Join(dir, "SLAMAutoNavConsole", "config.json")
}

func logFilePath() string {
	dir, err := os.UserConfigDir()
	if err != nil || dir == "" {
		exe, _ := os.Executable()
		return filepath.Join(filepath.Dir(exe), "launcher.log")
	}
	p := filepath.Join(dir, "SLAMAutoNavConsole", "logs")
	_ = os.MkdirAll(p, 0o755)
	return filepath.Join(p, "launcher.log")
}

func loadConfig() Config {
	cfg := Config{
		Distro:    defaultDistro,
		Workspace: "$HOME/ros2_ws",
		Port:      defaultPort,
		RepoURL:   defaultRepoURL,
	}
	// Check alongside exe first (written by installer), then per-user AppData
	exe, _ := os.Executable()
	candidates := []string{
		configPath(),
		filepath.Join(filepath.Dir(exe), "config.json"),
	}
	for _, p := range candidates {
		data, err := os.ReadFile(p)
		if err != nil {
			continue
		}
		var loaded Config
		if err := json.Unmarshal(data, &loaded); err == nil {
			if loaded.Distro != "" {
				cfg.Distro = loaded.Distro
			}
			if loaded.User != "" {
				cfg.User = loaded.User
			}
			if loaded.Workspace != "" {
				cfg.Workspace = loaded.Workspace
			}
			if loaded.Port > 0 {
				cfg.Port = loaded.Port
			}
			if loaded.RepoURL != "" {
				cfg.RepoURL = loaded.RepoURL
			}
			cfg.UseCN = loaded.UseCN
			cfg.Mirror = loaded.Mirror
			break
		}
	}
	return cfg
}

func saveConfig(cfg Config) error {
	p := configPath()
	if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
		return err
	}
	data, err := json.MarshalIndent(cfg, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(p, data, 0o644)
}

// decodeWSLOutput handles UTF-16LE output that wsl.exe emits on Windows.
func decodeWSLOutput(raw []byte) string {
	if len(raw) >= 2 && raw[0] == 0xFF && raw[1] == 0xFE {
		raw = raw[2:]
	}
	// Heuristic: UTF-16LE contains NUL bytes for ASCII text.
	if len(raw) >= 2 && bytes.IndexByte(raw, 0) >= 0 {
		n := len(raw) / 2
		u16 := make([]uint16, n)
		for i := 0; i < n; i++ {
			u16[i] = uint16(raw[2*i]) | uint16(raw[2*i+1])<<8
		}
		return strings.TrimSpace(string(utf16.Decode(u16)))
	}
	return strings.TrimSpace(string(raw))
}

func runHidden(name string, args ...string) (string, error) {
	cmd := exec.Command(name, args...)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	out, err := cmd.CombinedOutput()
	return decodeWSLOutput(out), err
}

func listWSLDistros() ([]string, error) {
	out, err := runHidden("wsl.exe", "-l", "-q")
	if err != nil {
		return nil, err
	}
	var distros []string
	for _, line := range strings.Split(out, "\n") {
		s := strings.TrimSpace(strings.Trim(line, "\r\x00"))
		if s != "" {
			distros = append(distros, s)
		}
	}
	return distros, nil
}

func findUbuntuDistro(preferred string) (string, bool, error) {
	distros, err := listWSLDistros()
	if err != nil {
		return "", false, err
	}
	for _, d := range distros {
		if strings.EqualFold(d, preferred) {
			return d, true, nil
		}
	}
	for _, d := range distros {
		low := strings.ToLower(d)
		if strings.Contains(low, "ubuntu-22.04") || low == "ubuntu" {
			return d, true, nil
		}
	}
	return "", false, nil
}

func wslArgs(cfg Config, distro string, bashCmd string) []string {
	args := []string{"-d", distro}
	if cfg.User != "" {
		args = append(args, "-u", cfg.User)
	}
	args = append(args, "--", "bash", "-lc", bashCmd)
	return args
}

func detectPort(cfg Config, distro string) int {
	script := fmt.Sprintf(
		`source /opt/ros/humble/setup.bash 2>/dev/null; source %s/install/setup.bash 2>/dev/null; python3 -c "from robot_console import config; print(config.load()['server']['port'])" 2>/dev/null || echo %d`,
		cfg.Workspace, cfg.Port,
	)
	out, err := runHidden("wsl.exe", wslArgs(cfg, distro, script)...)
	if err != nil {
		return cfg.Port
	}
	re := regexp.MustCompile(`\b([1-9][0-9]{2,4})\b`)
	matches := re.FindAllStringSubmatch(out, -1)
	if len(matches) > 0 {
		var p int
		_, _ = fmt.Sscanf(matches[len(matches)-1][1], "%d", &p)
		if p > 0 && p <= 65535 {
			return p
		}
	}
	return cfg.Port
}

func isConsoleUp(port int) bool {
	client := &http.Client{Timeout: 1200 * time.Millisecond}
	resp, err := client.Get(fmt.Sprintf("http://127.0.0.1:%d/api/stacks", port))
	if err != nil {
		return false
	}
	_, _ = io.Copy(io.Discard, resp.Body)
	_ = resp.Body.Close()
	return resp.StatusCode == http.StatusOK
}

func isConsoleInstalled(cfg Config, distro string) (string, bool) {
	script := fmt.Sprintf(
		`for p in %s/src/slam-autonav-console/robot_console/install/start_console.sh %s/src/robot_console/install/start_console.sh; do [ -f "$p" ] && { echo "$p"; exit 0; }; done; exit 1`,
		cfg.Workspace, cfg.Workspace,
	)
	out, err := runHidden("wsl.exe", wslArgs(cfg, distro, script)...)
	if err != nil || out == "" {
		return "", false
	}
	lines := strings.Split(out, "\n")
	path := strings.TrimSpace(lines[len(lines)-1])
	return path, strings.HasSuffix(path, "start_console.sh")
}

func openBrowserUI(port int) {
	url := fmt.Sprintf("http://localhost:%d", port)
	edgePaths := []string{
		filepath.Join(os.Getenv("ProgramFiles(x86)"), "Microsoft", "Edge", "Application", "msedge.exe"),
		filepath.Join(os.Getenv("ProgramFiles"), "Microsoft", "Edge", "Application", "msedge.exe"),
	}
	for _, edge := range edgePaths {
		if _, err := os.Stat(edge); err == nil {
			cmd := exec.Command(edge, "--app="+url)
			if err := cmd.Start(); err == nil {
				return
			}
		}
	}
	_ = exec.Command("explorer.exe", url).Start()
}

func openInteractiveTerminal(title string, wslCmdArgs []string) error {
	// Prefer Windows Terminal if present; fall back to conhost via cmd /k.
	if wt, err := exec.LookPath("wt.exe"); err == nil {
		args := append([]string{"--title", title, "wsl.exe"}, wslCmdArgs...)
		return exec.Command(wt, args...).Start()
	}
	args := append([]string{"/c", "start", title, "wsl.exe"}, wslCmdArgs...)
	return exec.Command("cmd.exe", args...).Start()
}

func launchSetup(cfg Config, distro string, cnFlag bool) error {
	exe, _ := os.Executable()
	setupScript := filepath.Join(filepath.Dir(exe), "bootstrap-wsl.ps1")
	if _, err := os.Stat(setupScript); err == nil {
		args := []string{"-NoProfile", "-ExecutionPolicy", "Bypass", "-File", setupScript, "-Distro", distro}
		if cnFlag {
			args = append(args, "-CN")
		}
		return exec.Command("powershell.exe", args...).Start()
	}
	return errors.New("bootstrap-wsl.ps1 not found next to the launcher executable")
}

func stopConsole(cfg Config, distro string, port int) error {
	if isConsoleUp(port) {
		client := &http.Client{Timeout: 5 * time.Second}
		req, _ := http.NewRequest(http.MethodPost, fmt.Sprintf("http://127.0.0.1:%d/api/interrupt", port), nil)
		resp, err := client.Do(req)
		if err == nil {
			_, _ = io.Copy(io.Discard, resp.Body)
			_ = resp.Body.Close()
		}
	}
	// Send SIGTERM to the console process inside WSL so its finally block drains recordings and stops child stacks.
	script := `pkill -TERM -f "robot_console\.main|ros2 run robot_console console|robot_console/console" 2>/dev/null || true`
	_, err := runHidden("wsl.exe", wslArgs(cfg, distro, script)...)
	return err
}

func openLogsFolder(cfg Config, distro string) {
	script := `source /opt/ros/humble/setup.bash 2>/dev/null; source ` + cfg.Workspace + `/install/setup.bash 2>/dev/null; d=$(python3 -c "from robot_console import config; print(config.load()['server']['log_dir'])" 2>/dev/null || echo "$HOME/robot_console_data/logs"); mkdir -p "$d"; wslpath -w "$d"`
	out, err := runHidden("wsl.exe", wslArgs(cfg, distro, script)...)
	if err == nil && out != "" {
		lines := strings.Split(out, "\n")
		winPath := strings.TrimSpace(lines[len(lines)-1])
		if winPath != "" {
			_ = exec.Command("explorer.exe", winPath).Start()
			return
		}
	}
	_ = exec.Command("explorer.exe", filepath.Dir(logFilePath())).Start()
}

func startConsoleBackground(cfg Config, distro string, startScript string, port int) error {
	logPath := logFilePath()
	logFile, err := os.OpenFile(logPath, os.O_CREATE|os.O_WRONLY|os.O_APPEND, 0o644)
	if err != nil {
		return err
	}
	_, _ = fmt.Fprintf(logFile, "\n[%s] Starting SLAM and AutoNav Console (%s)\n", time.Now().Format(time.RFC3339), distro)

	// Run ros2 run robot_console console directly in WSL so Windows manages the process without a lingering cmd window.
	consoleDir := filepath.ToSlash(filepath.Dir(filepath.Dir(startScript)))
	bashCmd := fmt.Sprintf(
		`set +u; source /opt/ros/humble/setup.bash; source %s/install/setup.bash; cd %q; exec ros2 run robot_console console`,
		cfg.Workspace, consoleDir,
	)
	cmd := exec.Command("wsl.exe", wslArgs(cfg, distro, bashCmd)...)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	cmd.Stdout = logFile
	cmd.Stderr = logFile
	if err := cmd.Start(); err != nil {
		_ = logFile.Close()
		return err
	}

	// Poll up to 45 seconds for the HTTP API to come online.
	deadline := time.Now().Add(45 * time.Second)
	for time.Now().Before(deadline) {
		if isConsoleUp(port) {
			openBrowserUI(port)
			return nil
		}
		time.Sleep(500 * time.Millisecond)
	}
	return fmt.Errorf("console did not respond on http://localhost:%d within 45 s.\n\nSee log:\n%s", port, logPath)
}

func main() {
	action := flag.String("action", "start", "start | stop | restart | logs | setup | terminal | status")
	distroFlag := flag.String("distro", "", "override WSL distro name")
	cnFlag := flag.Bool("cn", false, "use mainland China mirrors during setup")
	quietFlag := flag.Bool("quiet", false, "print to stdout instead of showing message boxes")
	flag.Parse()

	cfg := loadConfig()
	if *distroFlag != "" {
		cfg.Distro = *distroFlag
	}
	if *cnFlag {
		cfg.UseCN = true
	}

	notify := func(title, msg string, icon uintptr) {
		if *quietFlag {
			fmt.Printf("[%s] %s\n", title, msg)
			return
		}
		messageBox(title, msg, mbOK|icon)
	}

	// Check wsl.exe availability
	if _, err := exec.LookPath("wsl.exe"); err != nil {
		notify(appTitle, "WSL2 (wsl.exe) is not installed on this Windows system.\n\nPlease run 'Setup / Repair Environment' from the Start Menu or run:\n  wsl --install -d Ubuntu-22.04", mbIconError)
		os.Exit(1)
	}

	distro, found, err := findUbuntuDistro(cfg.Distro)
	if err != nil || !found {
		if *action == "setup" {
			if err := launchSetup(cfg, cfg.Distro, cfg.UseCN); err != nil {
				notify(appTitle, "Failed to start WSL environment setup:\n"+err.Error(), mbIconError)
				os.Exit(1)
			}
			return
		}
		if *quietFlag {
			fmt.Printf("Ubuntu 22.04 WSL distro not found (expected %s).\n", cfg.Distro)
			os.Exit(1)
		}
		ans := messageBox(
			appTitle,
			fmt.Sprintf("Ubuntu 22.04 WSL2 distribution (%s) was not found.\n\nWould you like to run the guided WSL2 + ROS 2 Humble environment setup now?", cfg.Distro),
			mbYesNo|mbIconQuestion,
		)
		if ans == idYes {
			if err := launchSetup(cfg, cfg.Distro, cfg.UseCN); err != nil {
				notify(appTitle, "Failed to launch setup:\n"+err.Error(), mbIconError)
				os.Exit(1)
			}
		}
		return
	}

	if distro != cfg.Distro {
		cfg.Distro = distro
		_ = saveConfig(cfg)
	}

	switch strings.ToLower(*action) {
	case "setup":
		if err := launchSetup(cfg, distro, cfg.UseCN); err != nil {
			notify(appTitle, "Failed to launch environment setup:\n"+err.Error(), mbIconError)
			os.Exit(1)
		}
		return

	case "logs":
		openLogsFolder(cfg, distro)
		return

	case "status":
		port := detectPort(cfg, distro)
		if isConsoleUp(port) {
			fmt.Printf("running http://localhost:%d (distro=%s)\n", port, distro)
			os.Exit(0)
		}
		fmt.Printf("stopped (distro=%s, port=%d)\n", distro, port)
		os.Exit(3)

	case "stop":
		port := detectPort(cfg, distro)
		if !isConsoleUp(port) {
			notify(appTitle, fmt.Sprintf("SLAM and AutoNav Console is not running on port %d.", port), mbIconInformation)
			return
		}
		if err := stopConsole(cfg, distro, port); err != nil {
			notify(appTitle, "Failed to stop the console:\n"+err.Error(), mbIconError)
			os.Exit(1)
		}
		notify(appTitle, "Stop signal sent to SLAM and AutoNav Console.", mbIconInformation)
		return

	case "restart":
		port := detectPort(cfg, distro)
		if isConsoleUp(port) {
			_ = stopConsole(cfg, distro, port)
			deadline := time.Now().Add(15 * time.Second)
			for time.Now().Before(deadline) && isConsoleUp(port) {
				time.Sleep(500 * time.Millisecond)
			}
		}
		startScript, ok := isConsoleInstalled(cfg, distro)
		if !ok {
			notify(appTitle, "Console installation not found in WSL. Please run 'Setup / Repair Environment' first.", mbIconError)
			os.Exit(1)
		}
		if err := startConsoleBackground(cfg, distro, startScript, port); err != nil {
			notify(appTitle, "Restart failed:\n"+err.Error(), mbIconError)
			os.Exit(1)
		}
		return

	case "terminal":
		startScript, ok := isConsoleInstalled(cfg, distro)
		if !ok {
			notify(appTitle, "Console installation not found in WSL. Please run 'Setup / Repair Environment' first.", mbIconError)
			os.Exit(1)
		}
		if err := openInteractiveTerminal(appTitle, wslArgs(cfg, distro, fmt.Sprintf(`bash %q`, startScript))); err != nil {
			notify(appTitle, "Failed to open terminal:\n"+err.Error(), mbIconError)
			os.Exit(1)
		}
		return

	default: // "start"
		startScript, ok := isConsoleInstalled(cfg, distro)
		if !ok {
			if *quietFlag {
				fmt.Println("Console not installed in WSL.")
				os.Exit(1)
			}
			ans := messageBox(
				appTitle,
				fmt.Sprintf("SLAM and AutoNav Console is not yet installed inside WSL (%s).\n\nRun the automatic ROS 2 Humble + Console installer now?", distro),
				mbYesNo|mbIconQuestion,
			)
			if ans == idYes {
				if err := launchSetup(cfg, distro, cfg.UseCN); err != nil {
					notify(appTitle, "Failed to launch setup:\n"+err.Error(), mbIconError)
					os.Exit(1)
				}
			}
			return
		}
		port := detectPort(cfg, distro)
		if isConsoleUp(port) {
			openBrowserUI(port)
			return
		}
		if err := startConsoleBackground(cfg, distro, startScript, port); err != nil {
			notify(appTitle, "Failed to start SLAM and AutoNav Console:\n"+err.Error(), mbIconError)
			os.Exit(1)
		}
	}
}
