# Contributing to `islamic-data-json` | المساهمة في المشروع

Thank you for helping improve this open-source Islamic developer dataset!

## Integrity & Schema Standards
All contributions MUST preserve the strict data integrity checks enforced in `.github/workflows/validate.yml`:
1. **UTF-8 without BOM:** Every `.json` file must be encoded in clean UTF-8 without a Byte Order Mark (`EF BB BF`).
2. **Quran Completeness:** Any Tafsir or Audio Reciter dataset must cover all `114` surahs and `6,236` ayahs (`id` `1..6236`).
3. **Verified Audio URLs:** Every audio reciter added to `audio/reciters.json` must return HTTP `200` for both `001001.mp3` and `114006.mp3`.
4. **Scholarly Attribution:** Preserve accurate Arabic & English scholar/institution attributions in `metadata`.

## Pull Request Workflow
1. Fork the repository and create a feature branch.
2. Make your additions or fixes while keeping existing schemas unchanged.
3. Run the validation script from `.github/workflows/validate.yml` locally before opening a Pull Request.
