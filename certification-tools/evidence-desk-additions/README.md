# Evidence Desk additions (to be merged into the Evidence Desk)

- `doc_review.py` – detailed review of each document against what the loaded rating asks for. The document is classified
  (architectural, landscape, plumbing, lighting / electrical, HVAC drawing; datasheet; invoice; test report; certificate;
  calculation; policy / declaration; energy model report), its review parameters are taken from the library, and only the
  parameters that the rating's Document Tracker asks for are checked. Each check is Found (value and the words it was found in)
  or Missing (with a request to the document's author). Works for IGBC, LEED and EDGE workbooks alike.
- `Schedule_Nightly_Run.bat` – creates a Windows scheduled task that runs the full loop on a project every night, so the
  register, narratives, pending list and reviews are up to date in the morning without anyone at the PC.
