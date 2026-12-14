# ICBM 152 Nonlinear Symmetric template, version 2009b

An unbiased, left-right symmetric average of the T1-weighted, T2-weighted and PD-weighted MRI scans
of 152 young adults from the International Consortium for Brain Mapping (ICBM), built at the
Montreal Neurological Institute (MNI) by Fonov et al. (2009, 2011), sampled at 0.5 mm.
It is one of six ICBM 2009 nonlinear templates that the MNI distributes
(https://nist.mni.mcgill.ca/icbm-152-nonlinear-atlases-2009/), and with its asymmetric sister the
only one at 0.5 mm. The 2009b versions include only the T1w, T2w and PDw averages: no masks and no
tissue probability maps. All six describe the same anatomy and differ in sampling and
preprocessing; the MNI does not state which version of N3 corrected the 2009b scans.

## Participants

152 healthy young adults (86 men, 66 women), aged 18 to 44 years (mean 25.0, SD 4.9),
scanned on a Philips 1.5 T Gyroscan at the MNI as part of the ICBM project
(Mazziotta et al., 1995). These are the subjects of the linear ICBM152 template.
The 0.5 mm sampling of the template is finer than that of the scans:

- T1w: spoiled gradient echo, sagittal, 140 contiguous 1 mm slices,
  TR 18 ms, TE 10 ms, flip angle 30°.
- PDw and T2w: dual-contrast fast spin echo, axial, TR 3300 ms, TE 34 ms and 120 ms,
  2 mm slices.

## Methods

Each scan was corrected for intensity non-uniformity (N3; Sled et al., 1998),
its intensities scaled linearly to the range of the ICBM152 template,
registered linearly (nine parameters) to the ICBM152 stereotaxic space with `mritotal`
(Collins et al., 1994), and brain-masked with BET (Smith, 2002).

The T1w average was then built iteratively, starting from the linear ICBM152 template:
at each iteration, every scan was registered nonlinearly to the current average with ANIMAL
(Collins et al., 1995), and a new average was computed from the registered scans,
with registrations at finer scales as the iterations went on (20 iterations until convergence).
For the symmetric template, each scan was registered twice per iteration, as it is and flipped
left to right, with the two mappings constrained to agree, and each new average was replaced by
its mean with its mirror image, so that the average is symmetric (Fonov et al., 2011).
The T2w and PDw averages were made with the deformations estimated on the T1w scans.

No paper describes the 0.5 mm version. The histories recorded in the MNI's files show each
average computed in April 2009 as the mean of an average and its mirror image.

## Files

The files come from the MNI's NIfTI distribution (`mni_icbm152_nlin_sym_09b_nifti.zip`), in RAS
orientation, with their coordinates labelled as MNI152 space (NIfTI sform and qform codes 4).
The three averages are stored as int16 with a scaling slope (`scl_slope` about 0.003,
`scl_inter` 0; `scripts/rescale_intensities.py`), so they read as the MNI's values within 0.0017.
Their grid starts at the same voxel centre as that of the 2009a templates (-98, -134, -72 mm), so
every voxel centre of 2009a is also one of 2009b. Along x, the grid runs from -98 to 98.5 mm: every
column but the last (x = 98.5 mm, outside the head) equals its mirror image about x = 0.
The copies added to TemplateFlow in March 2022 held the MNI's values rescaled so that their 99.9th
percentile was 10000, rounded to whole numbers; they were replaced in December 2026.

| Files | Content |
|---|---|
| `res-1` `T1w`, `T2w`, `PDw` | The averages, at 0.5 mm (394 × 466 × 378 voxels) |
| `atlas-AllenHuman2020` `res-1` `dseg` | Allen Human Reference Atlas - 3D, 2020 (141 whole-brain structures, CC-BY-4.0; see `docs/atlases/AllenHuman2020.md`) |
| `atlas-Xiao2019` `res-1` `dseg` | Xiao et al. (2019) manual subcortical segmentation (22 bilateral labels / 11 structures, CC-BY-4.0; see `docs/atlases/Xiao2019.md`) |

## License

The template is distributed under the MNI's copyright notice (`LicenseRef-HPND-MNI`, in `LICENSE`).

## References

- Collins DL, Neelin P, Peters TM, Evans AC (1994). Automatic 3D intersubject registration of MR
  volumetric data in standardized Talairach space. J Comput Assist Tomogr 18(2):192-205.
  https://doi.org/10.1097/00004728-199403000-00005
- Collins DL, Holmes CJ, Peters TM, Evans AC (1995). Automatic 3-D model-based neuroanatomical
  segmentation. Hum Brain Mapp 3(3):190-208. https://doi.org/10.1002/hbm.460030304
- Fonov VS, Evans AC, McKinstry RC, Almli CR, Collins DL (2009). Unbiased nonlinear average
  age-appropriate brain templates from birth to adulthood. NeuroImage 47(S1):S102.
  https://doi.org/10.1016/S1053-8119(09)70884-5
- Fonov V, Evans AC, Botteron K, Almli CR, McKinstry RC, Collins DL (2011). Unbiased average
  age-appropriate atlases for pediatric studies. NeuroImage 54(1):313-327.
  https://doi.org/10.1016/j.neuroimage.2010.07.033
- Mazziotta JC, Toga AW, Evans A, Fox P, Lancaster J (1995). A probabilistic atlas of the human
  brain: theory and rationale for its development. NeuroImage 2(2):89-101.
  https://doi.org/10.1006/nimg.1995.1012
- Sled JG, Zijdenbos AP, Evans AC (1998). A nonparametric method for automatic correction of
  intensity nonuniformity in MRI data. IEEE Trans Med Imaging 17(1):87-97.
  https://doi.org/10.1109/42.668698
- Smith SM (2002). Fast robust automated brain extraction. Hum Brain Mapp 17(3):143-155.
  https://doi.org/10.1002/hbm.10062
