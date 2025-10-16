#!/usr/bin/env python3
"""
Create SSM Parameter Store entries from the Parameters block in infra.yml.

Usage:
  python3 scripts/create_ssm_params.py --template infra.yml --prefix /gabriel --region us-east-1 --profile default

This will create one SSM parameter per CloudFormation parameter using the Default value if present.
"""
import argparse
import subprocess
import sys
import yaml


def run(cmd):
    print('+', ' '.join(cmd))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return r


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--template', default='infra.yml')
    p.add_argument('--prefix', default='/gabriel')
    p.add_argument('--region', default='us-east-1')
    p.add_argument('--profile', default='default')
    args = p.parse_args()

    try:
        with open(args.template, 'r') as f:
            doc = yaml.safe_load(f)
    except Exception as e:
        print('Failed to read template:', e)
        sys.exit(2)

    params = doc.get('Parameters', {}) if isinstance(doc, dict) else {}
    if not params:
        print('No Parameters found in', args.template)
        return

    for name, meta in params.items():
        default = meta.get('Default', '')
        ssm_name = f"{args.prefix}/{name}"
        print(f"Creating SSM parameter {ssm_name} (value='{default}')")
        cmd = [
            'aws', 'ssm', 'put-parameter',
            '--name', ssm_name,
            '--value', str(default),
            '--type', 'String',
            '--overwrite',
            '--region', args.region,
            '--profile', args.profile,
        ]
        r = run(cmd)
        if r.returncode != 0:
            print('Error:', r.stderr.strip())
        else:
            print(r.stdout.strip())


if __name__ == '__main__':
    main()
