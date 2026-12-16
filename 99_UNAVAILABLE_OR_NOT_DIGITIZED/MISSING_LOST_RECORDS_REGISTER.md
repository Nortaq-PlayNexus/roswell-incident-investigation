# Roswell missing, unavailable, and unresolved records register

This register separates three different conditions:

1. **Catalogue-only / not publicly digitized:** a live NARA catalogue record exists, but its record returned no public `digitalObjects` entry. This is a reference or physical-holdings lead, not proof that the record was destroyed.
2. **Reported destroyed or unavailable:** the existing evidence, especially the GAO report, says a class of records was destroyed or could not be found. The claim is preserved with its source; it is not treated as a recovered object.
3. **Unresolved original or custody gap:** a reproduction, transcription, later report, or catalogue lead exists, but the original, complete run, transfer receipt, or chain of custody was not located or inspected.

## Live NARA catalogue-only records

The live NARA descendant retrieval used for `00_INDEX/digital_objects.tsv` returned 198 descendant records and 19 records without a public digital object. The complete machine-readable list is `UNAVAILABLE_CATALOGUED_RECORDS.tsv`.

| Collection | Count | Meaning |
|---|---:|---|
| NAID 17618564 Roswell Report Source Files | 5 | Empty/nondigitized file units for Blankenship, Kovatch-Scott, Johnson, Schwaderer, and Walter |
| NAID 566658 moving images | 13 | Physical/reference film records including 341-ROSWELL-3, -4, -5, -6, -11, -18, -19, -23, -27, -29, -31, -37, and -44 |
| NAID 566843 sound recordings | 1 | 341-ROSWELLa-1, Art Bell Radio Program |

The other public digital objects in these three collections are enumerated in the manifest and are being downloaded or verified separately. Catalogue-listed physical media may have access, preservation, or rights restrictions that are not visible from the public object listing.

## Investigative missing or incomplete records

These leads come from the preserved investigation index at `00_INDEX/MASTER_INVESTIGATION_INDEX.md` and retain its conservative evidence distinctions.

| ID | Missing / unresolved item | Current evidence state |
|---|---|---|
| GAP-001 | Complete original 8 July RAAF press release and release log | Contemporary text is reproduced; original administrative copy not located |
| GAP-002 | Authenticated complete 9 July Roswell Daily Record issue | NARA appendix reproduction inspected; original issue custody and complete scan unresolved |
| GAP-003 | Original 509th/RAAF history, certification, and custody | Quoted/reproduced in later official material; original full scan and custody unreviewed |
| GAP-004 | Original FBI teletype image and routing metadata | Reproductions exist, including NARA object 311174695; original routing/custody metadata remains pending |
| GAP-005 | Fort Worth-to-Wright Field receipt or transfer record | No receipt or transfer record identified |
| GAP-006 | RAAF outgoing messages for July 1947 | GAO reports the broader range was destroyed |
| GAP-007 | RAAF administrative records, March 1945–December 1949 | GAO reports destruction; disposition authority is not established in the recovered public material |
| GAP-008 | Authenticated 1947 balloon launch/recovery logs | Later summary and transcription exist; no independent authenticated launch/recovery log found |
| GAP-009 | Original and complete Albert P. Crary journal | NARA lead RG 401, entry 124, box 1 and accession dossier NAID 335687454 exist, but no public digital child exposes the journal; later transcription is not the original |
| GAP-010 | Complete NYU progress/technical reports underlying the Flight 4 proposition | Selected later technical material is exposed; complete underlying set and Flight 4-specific original page remain uninspected |
| GAP-011 | 1947 weather and trajectory data | Later climatology/trajectory context exists; reproducible 1947 reconstruction not built |
| GAP-012 | Original 10 July Alamogordo Daily News issue | Report attachment reproduction exists; original issue identity and custody remain unverified |
| GAP-013 | 1956 KC-97 accident and medical records | Officially cited; direct accident/medical records pending |
| GAP-014 | Complete 1959 balloon-mishap accident and clinical records | NARA interview route exists; complete underlying file not reviewed |
| GAP-015 | Earliest body claim and witness chronology | Air Force gives a late-1970s framework; independent source audit remains incomplete |
| GAP-016 | Original later affidavits and interview recordings | Selected statement images reviewed; some pages/files and related audiovisual records remain pending |
| GAP-017 | Physical material, laboratory report, or authenticated specimen | None located in the inspected public record |
| GAP-018 | Contemporary intimidation/security-oath records | Later sworn statements report no threat or planned cover story; no contemporaneous independent record located |

## Important provenance limits

- A later report, transcription, photograph, OCR derivative, or catalogue description is not silently promoted to an original record.
- A public digital object is not automatically evidence that its underlying historical document is authentic; the source class and custody notes remain in the master index.
- “Not found,” “not publicly digitized,” and “destroyed” are separate statuses. The TSV and this register preserve those distinctions.
- The NARA media collections include physical holdings that may be unavailable for online download. Their absence from the local binary archive is therefore an explicit lead, not an assertion of loss.
