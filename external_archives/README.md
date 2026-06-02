# External Archives

Place local external project archives here before running the importer.

Expected files:

```text
external_archives/propNav-master.zip
external_archives/threeD-master.zip
```

Run:

```bash
python tools/import_external_archives.py --replace
```

The importer will extract text based source and data files into:

```text
third_party/propNav
third_party/threeD
```

It will also copy trajectory replay files into:

```text
sample_data/propnav
```

Large media files such as MP4, GIF, WMV, JPG, and PNG files are intentionally skipped.

## Uploaded archive checksums

The uploaded archives used while adding this workflow had these SHA256 checksums:

```text
propNav-master.zip
80cf5a0b7feb7a7c5e580825c3f96dc13b087982033d474efe0d685fa7930a9d

threeD-master.zip
f75f56343f54fb44e6be60a29207132a6d7e12d71d7e86d5b1413a3e8a0a42c5
```

## Boundary

These external projects are imported as optional third party reference and replay data sources.

LaunchControl uses trajectory files for replay and inspection. Launcher hardware profile values remain user supplied.
