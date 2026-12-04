# Selected source-artifact hashes

These are hashes of the local files used during the research. The files themselves are not included. For files with a published QNAP catalog digest, re-check the catalog entry and downloaded bytes before use.

| Artifact | Source / version | Local SHA-256 | Additional integrity evidence |
|---|---|---|---|
| QNAP QXP-1600eS Ubuntu `mv14xx` archive | QNAP download catalog `model_id=402`, 2022-03 | `8b2a3b9fa357bee191e6a62bbdafc8468f87ce92e1a686242d73a9a7e6f911a9` | Catalog MD5 `3c94d295961d680c2e31117dcfa1205e` |
| QNAP QTS GPL split archive part `.0` | QTS 5.2.3, `QTS_Kernel_5.2.3.20250218.0.tar.gz` | `9b980d20545a6cd936f39a1da5f445e648c0abd8a9f9de8e29699911265e788e` | Official split source package; concatenate with `.1` before extraction |
| QNAP QTS GPL split archive part `.1` | QTS 5.2.3, `QTS_Kernel_5.2.3.20250218.1.tar.gz` | `078a7c53a77fa3fd0541ca4420d94a1caa6460777eca0b8c8ebc989dd8f4d484` | Official split source package; concatenate with `.0` before extraction |
| TS-X85 factory DOM recovery image | `F_TS-X85_20170210-1.3.0_512M.img` | `f20135fd305289942d209e935246bbc888d69252ebe65e9903228378e5b3843c` | Direct QNAP recovery-image URL in `docs/EVIDENCE_AND_PROVENANCE.md` |
| QTS firmware package | `TS-X85_20261114-5.2.11.3683.zip` | `fa11f3ee80354831e6f5cd6cd5d1cd1516dad3d68201d53fd029281d051e7ea8` | QNAP catalog and downloaded package recorded in `evidence/firmware/` |
| QuTS hero firmware package | `TS-X85_20261114-6.1.0.3678.zip` | `ee904e89f62bf0c5a37a154012b8cd6039a52c1fb3cfa9bd1689073fbe7b2d41` | QNAP catalog and downloaded package recorded in `evidence/firmware/` |

The community driver snapshot is identified by Git commit `c86a27e1d4936460fb17970e0ca970d5fc9f5923`; it is not bundled here. The raw evidence collection and extracted trees were not byte-for-byte vendored into this repository.
