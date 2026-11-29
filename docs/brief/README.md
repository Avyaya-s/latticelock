# Two-page project brief

The PDF contains the project summary, architecture, recorded results and fallback video on page 1, and the threat model on page 2. The design uses black ink on a white background. The video link is clickable.

To rebuild from the repository root, install `reportlab` in the document-building environment and run:

```sh
python docs/brief/build_brief.py
```

The builder uses Arial, Georgia and Consolas on Windows, or DejaVu fonts on Linux. It writes `output/pdf/yugaantar-two-page-brief.pdf`, copies the same PDF to `docs/brief/brief.pdf`, and regenerates the HTML companion. Edit the content in `build_brief.py` before rebuilding. The brief records the current Git HEAD as its source revision.

The performance and test results are the measurements already recorded in the brief on `origin/main` at `f1105748c6f9a760e62216d1a7878e801a071757`, dated 27 November 2026. They were not rerun as part of this document refresh. YouTube page metadata was checked without sign-in on that date: the supplied link returned an available video titled “trust but verify demo”, with a duration of 276 seconds (4:36). This metadata check does not claim a manual playback review.
