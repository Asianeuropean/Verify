# Verify

Public registers of documents issued by Asian & European Trading Limited and Orbis Mining Zambia Limited.
Read by the verification pages on the company websites. Edited only by the Director.

- omzl/registry.json and omzl/proofs/: Orbis Mining Zambia Limited
- tools/registry_tool.py: adds documents and changes status (Python 3)

## How anyone can verify a document

1. Open https://www.orbisminingzambia.com/verify/ and select the PDF. Your browser calculates its SHA-256. The file is not uploaded.
2. The page looks the hash up in omzl/registry.json. A match shows the document ID, date, status and Bitcoin timestamp.
3. For independent proof, download the .ots file from omzl/proofs/ and check it with the PDF at https://opentimestamps.org/.

Each entry holds: id, title, issued, signed_at, sha256, status (valid, superseded, revoked), proof, bitcoin (status, date, block).
The register lists hashes only. It never stores the documents.
