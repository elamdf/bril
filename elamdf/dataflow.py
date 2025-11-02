from cfg import cfg, get_block_list
from collections import defaultdict

from util import flatten
import json
import sys


def cfg_preds(prog_cfg, name):
    preds = []
    for block, succs in prog_cfg.items():
        if name in succs:
            preds.append(block)
    return preds


def workman(prog, init, transfer, merge):
    prog_cfg = cfg(prog)

    label_to_insts = {}
    for f in prog['functions']:
        bmap = get_block_list(f)
        label_to_insts.update(dict(bmap))

    print(prog_cfg)
    _in = defaultdict(set)
    out = defaultdict(set)
    _in['main'] = init

    worklist = list(prog_cfg.keys())

    while worklist:
        b = worklist.pop(0)

        out[b] = merge([_in[p] for p in prog_cfg[b]])
        old_in = _in[b]
        _in[b] = transfer(label_to_insts[b], out[b])
        if _in[b] != old_in:
            worklist.extend(cfg_preds(prog_cfg, b))
    return _in, out


def union_merge(labels):
    return set().union(*labels)


def live_variables_transfer(insts, live):
    read = set()
    blind_written = set()
    written = set()

    for inst in insts:

        if 'args' in inst:
            for a in inst['args']:
                read.add(a)

        if 'dest' in inst:
            if inst['dest'] not in read:
                blind_written.add(inst['dest'])
            written.add(inst['dest'])
        pass

    return (live - written).union(read - blind_written)

    # if we could determine when a variable is declared, we could probably prune this a bit


if __name__ == "__main__":
    prog = json.load(sys.stdin)
    _in, out = workman(prog, [], live_variables_transfer, union_merge)
    prog_cfg = cfg(prog)

    for lab in prog_cfg.keys():
        print(f"label {lab} in {_in[lab]} out {out[lab]}")
