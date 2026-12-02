BoneFusion-Net - Supplementary Patient-Disjoint Split (Reviewer Comment 4)

The three manifest CSVs are byte-for-byte unchanged from the supplied
Supplementary_Patient_Disjoint_Split.zip. Their SHA-256 hashes match the
manifest hashes recorded in Notebook 11. No split assignments were changed.

Files
- train_patient_disjoint.csv, val_patient_disjoint.csv, test_patient_disjoint.csv:
  exact image membership and metadata, including dataset-level patient_id,
  anatomical region (body_part), study_id, label, filepath, filename, MD5 and pHash.
  Paths refer to the reorganized Kaggle working copy, not a portable image archive.
  The source identifiers are dataset identifiers, not real-world patient names.
  The class folder 'fracture' is the working copy's positive MURA abnormality label.
- notebook-1-patient-disjoint-wise-split.ipynb: original split-generation code.
  It expects the original clean_image_metadata.csv at its configured Kaggle path.
  Its original study-count expression is not the corrected study grouping.
- patient_split_summary.csv, bodypart_distribution.csv, patient_overlap_audit.csv:
  existing supplementary outputs. The supplied split summary already contains
  the corrected study counts (10311, 2149, 2194).
- notebook11_split_audit.csv, notebook11_overlap_audit.csv:
  saved revision-stage outputs from Notebook 11.
- manifest_sha256.json: exact recorded manifest hashes from Notebook 11.
- verify_split.py: CPU-only verification of released membership and recorded
  overlap, including replay of the two-stage GroupShuffleSplit (seed 42).
- manifest_verification_report.json: output from running the verification script.

Verification
Extract the archive. Install pandas and scikit-learn if necessary, then run:
    python verify_split.py
To additionally compare against the original cleaned metadata, if available:
    python verify_split.py --metadata /path/to/clean_image_metadata.csv

The corrected study unit is (patient_id, body_part, study_id). Older group IDs
based on patient_id and study_id alone are retained in the exact manifests for
provenance, but must not be used to aggregate predictions in the revised analysis.
The default replay reconstructs the cleaned metadata membership from the three
manifests; it does not independently reproduce raw-image cleaning. Hash checks
compare stored manifest bytes and recorded image hashes, not raw image files.
Four distinct recorded perceptual-hash values occur across partitions. These
are screening flags and not confirmed image duplicates. No claim of complete
absence of visually similar images is made.

The original radiographs and trained weights are not included. The dataset
must be acquired from its source under its applicable access and usage terms.
