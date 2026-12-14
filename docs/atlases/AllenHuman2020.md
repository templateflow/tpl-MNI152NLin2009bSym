# Allen Human Reference Atlas - 3D, 2020

The Allen Human Reference Atlas - 3D, 2020 (v1.0.0; Ding et al., 2020; RRID:SCR_017764) is a
whole-brain 3D parcellation of 141 cortical, subcortical, white-matter, and ventricular structures
drawn directly on the 0.5 mm ICBM 152 Nonlinear Symmetric 2009b template.

## Methods

Song-Lin Ding adapted the 2D cellular-resolution adult human brain reference atlas and structural
ontology (Ding et al., 2016) directly onto the 0.5 mm ICBM 2009b Nonlinear Symmetric T1-weighted
MRI volume (`tpl-MNI152NLin2009bSym`). The original annotation volume (`annotation_full.nii.gz`)
stores 32-bit Allen ontology structure identifiers ranging from `10307` to `266441657`. To satisfy
TemplateFlow 2.0 unscaled `int16` discrete segmentation storage requirements, TemplateFlow uses
the exact 1-to-1 contiguous integer mapping (`1` to `141`) published in the Allen Institute's
official ITK-SNAP conversion (`examples/convert_to_itksnap/itksnap_annotation_full.nii.gz`) and
preserves every original Allen structure identifier (`allen_id`), parent structure identifier,
ontology path, acronym, and official hex color in `tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_dseg.tsv`.

## Files

- `tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_res-1_dseg.nii.gz`: 141-structure whole-brain
  discrete segmentation on the 0.5 mm (`394 x 466 x 378`) template grid (`int16`, unscaled, RAS+).
- `tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_dseg.tsv`: lookup table mapping indices `1-141` to
  Allen structure names, abbreviations, hex colors, and ontology identifiers.
- `tpl-MNI152NLin2009bSym_atlas-AllenHuman2020_dseg.json`: column definitions for extra Allen
  ontology fields.

## License

Released by the Allen Institute for Brain Science under the Creative Commons Attribution 4.0
International License (`CC-BY-4.0`, effective September 1, 2022, verified in the official
`README.pdf` at `download.alleninstitute.org`).

## References

- Ding SL, Royall JJ, Sunkin SM, Facer BAC, Lesnar P, Bernard A, Ng L, Lein ES (2020). Allen
  Human Reference Atlas - 3D, 2020 (Version 1.0.0) [Data set]. Allen Institute for Brain Science.
  RRID:SCR_017764.
  https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/
- Ding SL, Royall JJ, Sunkin SM, Ng L, Facer BAC, Lesnar P, Guillozet-Bongaarts A, McMurray B,
  Szafer A, Dolbeare TA, Stevens A, Tirrell L, Benner T, Caldejon S, Dalley RA, Dee N, Lau C,
  Nyhus J, Reding M, Riley ZL, Sandman D, Shen E, van der Kouwe A, Varjabedian A, Wright M,
  Zöllei L, Dang C, Knowles JA, Koch C, Phillips JW, Sestan N, Wohnoutka P, Zielke HR, Hohmann JG,
  Jones AR, Bernard A, Hawrylycz MJ, Hof PR, Fischl B, Lein ES (2016). Comprehensive
  cellular-resolution atlas of the adult human brain. J Comp Neurol 524(16):3127-3481.
  https://doi.org/10.1002/cne.24080
