#!/usr/bin/env python
"""Write a copy of an Eiger master file that links only to the data files present.

The deposited chess_20250924 collections contain the first half of each data
collection (e.g. 36 of the 72 data files), but their master files still link to
all of them. Stock dxtbx opens every linked data file when it reads a master
file, so dials.import fails on the missing ones, even with image_range.

This writes a copy of the master file in which the links to missing data files
are removed and the remaining links point to the data files by absolute path,
so the copy can be written outside the raw-data directory. Nothing else in the
master file is changed, and the raw data are left untouched.

usage: python trim_eiger_master.py MASTER OUTPUT
"""

import os
import shutil
import sys

import h5py


def trim_eiger_master(master, output):
    src_dir = os.path.dirname(os.path.abspath(master))
    shutil.copyfile(master, output)
    kept, removed = 0, 0
    with h5py.File(output, "r+") as f:
        data = f["entry/data"]
        for name in list(data):
            link = data.get(name, getlink=True)
            if not isinstance(link, h5py.ExternalLink):
                continue
            target = os.path.join(src_dir, link.filename)
            del data[name]
            if os.path.lexists(target):
                if not os.path.exists(target):  # e.g. an annexed file not yet fetched
                    raise FileNotFoundError(f"{target} is a broken link; run datalad get first")
                data[name] = h5py.ExternalLink(target, link.path)
                kept += 1
            else:
                removed += 1
    print(f"{output}: kept {kept} data file links, removed {removed} to missing files")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    trim_eiger_master(sys.argv[1], sys.argv[2])
