#!/usr/bin/env python3
"""Curate atlas-AllenHuman2020 and atlas-Xiao2019 for tpl-MNI152NLin2009bSym.

Downloads (if not already cached) and sanitizes:
1. Allen Human Reference Atlas - 3D, 2020 (v1.0.0, CC-BY-4.0)
   https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/
2. Xiao et al. (2019) Manual Subcortical Segmentations on ICBM2009b Sym (CC-BY-4.0)
   https://osf.io/xkqb3/
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import urllib.request

import nibabel as nb
import numpy as np
import pandas as pd

EXPECTED_SHAPE = (394, 466, 378)
EXPECTED_ZOOMS = (0.5, 0.5, 0.5)
EXPECTED_ORIGIN = (-98.0, -134.0, -72.0)

URLS = {
    "allen_raw": (
        "https://download.alleninstitute.org/informatics-archive/"
        "allen_human_reference_atlas_3d_2020/version_1/annotation_full.nii.gz"
    ),
    "allen_itk": (
        "https://download.alleninstitute.org/informatics-archive/"
        "allen_human_reference_atlas_3d_2020/version_1/examples/"
        "convert_to_itksnap/itksnap_annotation_full.nii.gz"
    ),
    "allen_csv": (
        "https://download.alleninstitute.org/informatics-archive/"
        "allen_human_reference_atlas_3d_2020/version_1/examples/"
        "voxel_count/voxel_count.csv"
    ),
    "xiao_sym": "https://osf.io/download/k7mbr/",
    "xiao_csv": "https://osf.io/download/7w2dy/",
}

XIAO_ABBREV = {
    "red nucleus": "RN",
    "substantia nigra": "SN",
    "subthalamic nucleus": "STN",
    "caudate": "Caud",
    "putamen": "Put",
    "globus pallidus externa": "GPe",
    "globus pallidus interna": "GPi",
    "thalamus": "Thal",
    "hippocampus": "Hipp",
    "nucleus accumbens": "NAcc",
    "amygdala": "Amyg",
}


def ensure_file(path: pathlib.Path, url: str) -> pathlib.Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def verify_and_save_dseg(img: nb.Nifti1Image, data_i16: np.ndarray, out_path: pathlib.Path) -> None:
    can = nb.as_closest_canonical(img)
    aff = can.affine.astype(np.float64)
    assert can.shape == EXPECTED_SHAPE, f"Shape mismatch: {can.shape} != {EXPECTED_SHAPE}"
    assert np.allclose(can.header.get_zooms()[:3], EXPECTED_ZOOMS, atol=1e-4), can.header.get_zooms()
    assert np.allclose(aff[:3, 3], EXPECTED_ORIGIN, atol=1e-3), aff[:3, 3]
    assert nb.aff2axcodes(aff) == ("R", "A", "S"), nb.aff2axcodes(aff)

    out_img = nb.Nifti1Image(data_i16.astype(np.int16), aff)
    out_img.set_data_dtype(np.int16)
    out_img.header.set_slope_inter(1.0, 0.0)
    out_img.header.set_xyzt_units("mm")
    out_img.set_sform(aff, code=4)
    out_img.set_qform(aff, code=4)
    nb.save(out_img, str(out_path))


def curate_allen(cache_dir: pathlib.Path, out_dir: pathlib.Path) -> None:
    raw_p = ensure_file(cache_dir / "allen2020/annotation_full.nii.gz", URLS["allen_raw"])
    itk_p = ensure_file(cache_dir / "allen2020/itksnap_annotation_full.nii.gz", URLS["allen_itk"])
    csv_p = ensure_file(cache_dir / "allen2020/examples/voxel_count.csv", URLS["allen_csv"])

    raw_img = nb.as_closest_canonical(nb.load(str(raw_p)))
    itk_img = nb.as_closest_canonical(nb.load(str(itk_p)))
    raw = np.asanyarray(raw_img.dataobj)
    itk = np.asanyarray(itk_img.dataobj)

    nz = itk > 0
    assert np.array_equal(nz, raw > 0), "Nonzero masks differ between raw and itksnap volumes"
    # Fast vectorized bijection verification
    itk_nz = itk[nz].astype(np.int64)
    raw_nz = raw[nz].astype(np.int64)
    # Sort by itk index to verify unique raw value per itk index
    order = np.argsort(itk_nz, kind="mergesort")
    itk_s = itk_nz[order]
    raw_s = raw_nz[order]
    idx_changes = np.flatnonzero(np.concatenate(([True], itk_s[1:] != itk_s[:-1])))
    mapping: dict[int, int] = {}
    for pos_i, start in enumerate(idx_changes):
        end = idx_changes[pos_i + 1] if pos_i + 1 < len(idx_changes) else len(itk_s)
        idx_val = int(itk_s[start])
        raw_slice = raw_s[start:end]
        assert np.all(raw_slice == raw_slice[0]), f"Non-bijective index {idx_val}"
        mapping[idx_val] = int(raw_slice[0])

    assert len(mapping) == 141, f"Expected 141 structures, got {len(mapping)}"
    assert len(set(mapping.values())) == 141, "Duplicate Allen IDs in mapping"

    verify_and_save_dseg(
        itk_img,
        itk.astype(np.int16),
        out_dir / "tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_res-1_dseg.nii.gz",
    )

    vc = pd.read_csv(csv_p).set_index("id")
    tsv_path = out_dir / "tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_dseg.tsv"
    with tsv_path.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.writer(fh, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "index",
                "name",
                "abbreviation",
                "color",
                "allen_id",
                "parent_structure_id",
                "structure_id_path",
            ]
        )
        for idx in sorted(mapping):
            aid = mapping[idx]
            row = vc.loc[aid]
            parent = row["parent_structure_id"]
            parent_str = "n/a" if pd.isna(parent) else str(int(parent))
            hex_col = f"#{str(row['color_hex_triplet']).strip().upper()}"
            name = " ".join(str(row["name"]).split())
            writer.writerow(
                [
                    idx,
                    name,
                    str(row["acronym"]).strip(),
                    hex_col,
                    aid,
                    parent_str,
                    str(row["structure_id_path"]).strip(),
                ]
            )

    sidecar = {
        "allen_id": {
            "Description": (
                "Original 32-bit Allen Human Brain Reference Atlas ontology structure ID "
                "from annotation_full.nii.gz, mapped bijectively onto contiguous int16 "
                "indices 1-141 matching Allen's official itksnap_annotation_full.nii.gz."
            )
        },
        "parent_structure_id": {
            "Description": "Allen ontology structure ID of the parent anatomical structure."
        },
        "structure_id_path": {
            "Description": "Hierarchical path of Allen ontology structure IDs from root to structure."
        },
    }
    (out_dir / "tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_dseg.json").write_text(
        json.dumps(sidecar, indent=2) + "\n", encoding="utf-8"
    )


def curate_xiao(cache_dir: pathlib.Path, out_dir: pathlib.Path) -> None:
    nii_p = ensure_file(cache_dir / "xiao2019/ICBM2009b_sym-SubCorSeg-500um.nii", URLS["xiao_sym"])
    csv_p = ensure_file(cache_dir / "xiao2019/subcortical-labels.csv", URLS["xiao_csv"])

    img = nb.as_closest_canonical(nb.load(str(nii_p)))
    raw = np.asanyarray(img.dataobj)
    rounded = np.rint(raw)
    assert np.allclose(raw, rounded, atol=1e-5), "Non-integer values in Xiao2019 segmentation"
    data_i16 = rounded.astype(np.int16)
    unique_vals = sorted(int(x) for x in np.unique(data_i16) if x > 0)
    assert unique_vals == list(range(1, 23)), f"Unexpected Xiao2019 labels: {unique_vals}"

    verify_and_save_dseg(
        img,
        data_i16,
        out_dir / "tpl-MNI152NLin2009bSym_atlas-Xiao2019_res-1_dseg.nii.gz",
    )

    tsv_path = out_dir / "tpl-MNI152NLin2009bSym_atlas-Xiao2019_dseg.tsv"
    with csv_p.open("r", encoding="utf-8") as in_fh, tsv_path.open(
        "w", encoding="utf-8", newline="\n"
    ) as out_fh:
        reader = csv.DictReader(in_fh)
        writer = csv.writer(out_fh, delimiter="\t", lineterminator="\n")
        writer.writerow(["index", "name", "abbreviation", "hemisphere"])
        for row in reader:
            idx = int(row["Label"])
            raw_name = row["Nuclei"].strip()
            low = raw_name.lower()
            if low.startswith("left "):
                hemisphere = "L"
                struct = low[len("left ") :]
                clean_name = f"Left {struct}"
            elif low.startswith("right "):
                hemisphere = "R"
                struct = low[len("right ") :]
                clean_name = f"Right {struct}"
            else:
                raise ValueError(f"Unexpected hemisphere prefix in {raw_name!r}")
            abbrev = f"{XIAO_ABBREV[struct]}_{hemisphere}"
            writer.writerow([idx, clean_name, abbrev, hemisphere])

    sidecar = {
        "hemisphere": {
            "Description": "Anatomical hemisphere of the bilateral subcortical structure.",
            "Levels": {"L": "left", "R": "right"},
        }
    }
    (out_dir / "tpl-MNI152NLin2009bSym_atlas-Xiao2019_dseg.json").write_text(
        json.dumps(sidecar, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory holding cached upstream downloads (downloads if absent).",
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent.parent,
        help="Target tpl-MNI152NLin2009bSym directory.",
    )
    args = parser.parse_args()
    curate_allen(args.cache_dir, args.out_dir)
    curate_xiao(args.cache_dir, args.out_dir)
    print("Curated atlas-AllenHuman2020 and atlas-Xiao2019 successfully.")


if __name__ == "__main__":
    main()
