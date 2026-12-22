"""Command-line validation for a runtime profile."""

import argparse
import json

from warehouse_robot_hardware.profile import load_profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile')
    args = parser.parse_args()
    profile = load_profile(args.profile)
    print(json.dumps({
        'profile_name': profile.profile_name,
        'mode': profile.mode,
        'available': profile.available,
        'capabilities': list(profile.capabilities),
        'requirements': [item.key for item in profile.requirements],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
