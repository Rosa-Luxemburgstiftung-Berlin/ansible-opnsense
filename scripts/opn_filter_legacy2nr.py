#! /usr/bin/env python3
# pylint: disable=invalid-name,missing-class-docstring,missing-function-docstring,super-with-arguments,consider-using-f-string

__doc__ = """
Simple script to convert the legacy opn_filter to opn_filter_nr.

Disclaimer: This is most likely incomplete and may contain errors.
"""

import argparse
import uuid
import yaml

class OPNDumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super(OPNDumper, self).increase_indent(flow, False)

class RawDescriptionArgumentDefaultsHelpFormatter(
        argparse.ArgumentDefaultsHelpFormatter,
        argparse.RawDescriptionHelpFormatter):
    pass

def debug(msg):
    if args.debug:
        print('# DEBUG : ' + msg)

# main
parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=RawDescriptionArgumentDefaultsHelpFormatter,
        epilog='Example: opn_filter_legacy2nr.py -f group_vars/opnsense.yml'
    )
parser.add_argument(
        '-f', '--file', help='yaml file to read', type=str,
        required=True,  dest='yamlfile', action='store'
    )
parser.add_argument(
        '-v', '--varname', help='varname to read',
        type=str, action='store',
        dest='varname', default='opn_filter'
    )
parser.add_argument(
        '-o', '--nrvarname', help='varname to use for writing',
        type=str, action='store',
        dest='nrvarname', default='opn_filter_nr'
    )
parser.add_argument(
        '-d', '--debug', help='debug', action='store_true'
    )
args = parser.parse_args()

with open(args.yamlfile, "r", encoding='UTF-8') as ymlfile:
    debug('reading file ' + args.yamlfile)
    yml = yaml.load(ymlfile, Loader=yaml.BaseLoader)
    opn_filter = yml[args.varname]
    debug('found %i legacy rules ...' % len(opn_filter))
    opn_filter_nr = {}
    for opnf in opn_filter:
        if not 'uuid' in opnf.keys():
            opnf['uuid'] = str(uuid.uuid4())
        opn_filter_nr[opnf['uuid']] = {}
        if 'descr' in opnf.keys():
            opn_filter_nr[opnf['uuid']]['description'] = opnf['descr']
        for kv in opnf['settings']:
            k = kv['key']
            v = kv['value']
            if k in ['category', 'floating']:
                continue
            if k == 'descr':
                opn_filter_nr[opnf['uuid']]['description'] = v
                continue
            if k == 'type':
                opn_filter_nr[opnf['uuid']]['action'] = v
                continue
            if k == 'statetype':
                opn_filter_nr[opnf['uuid']][k] = v.split()[0]
                continue
            # source
            if k in ['source/address', 'source/network']:
                opn_filter_nr[opnf['uuid']]['source_net'] = v
                continue
            if k == 'source/any' and v == '1':
                opn_filter_nr[opnf['uuid']]['source_net'] = 'any'
                continue
            if k == 'source/not':
                opn_filter_nr[opnf['uuid']]['source_not'] = v
                continue
            if k == 'source/port':
                opn_filter_nr[opnf['uuid']]['source_port'] = v
                continue
            # destination
            if k in ['destination/address', 'destination/network']:
                opn_filter_nr[opnf['uuid']]['destination_net'] = v
                continue
            if k == 'destination/any' and v == '1':
                opn_filter_nr[opnf['uuid']]['destination_net'] = 'any'
                continue
            if k == 'destination/not':
                opn_filter_nr[opnf['uuid']]['destination_not'] = v
                continue
            if k == 'destination/port':
                opn_filter_nr[opnf['uuid']]['destination_port'] = v
                continue
            # assume remaining are one 2 one
            # statetype, ipprotocol, protocol, ...
            opn_filter_nr[opnf['uuid']][k] = v

if opn_filter_nr:
    mainyamlvarname = args.nrvarname
    debug('converted %i new rules' % len(opn_filter_nr))
    print((
        yaml.dump({mainyamlvarname:opn_filter_nr}, Dumper=OPNDumper, indent=2,
            explicit_start=True, default_flow_style=False, sort_keys=False)
        ))
