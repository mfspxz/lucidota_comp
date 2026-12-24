# Exclusions from this snapshot

The local workspace is not a git repository and contains material that
should not be pushed as a raw dump, to a public repository.

Excluded categories:

- Secrets, credentials, tokens, salts, and secure-store material
- Private memory files and relationship notes
- Profile images and other personal media
- Voice history and voice-related data
- Browser artifacts and screenshots
- System prompt and other system/runtime files
- Scheduled-job internals and self-improvement bookkeeping
- GitHub snapshot sync metadata, which can reveal other repositories'
  targets, absolute local paths, commit SHAs, and selected files

Included instead: a written summary of the investigation, the work log,
and this exclusions list.
