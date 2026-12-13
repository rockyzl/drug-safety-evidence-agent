# Can a study establish that FDA withdrew a warning?

Could the STAR-RA study result, on its own, establish that the FDA withdrew its tofacitinib warning? This saved example lets a research analyst check the source behind each part of the answer. You can read it on GitHub or open the [Evidence Desk demo](https://drug-safety-evidence-agent-1038659864130.us-central1.run.app) and select **Did FDA remove the warning?** under **Explore six examples**. The selector plays back a recorded result without a new model call. [Recorded output](../reports/examples/fda-warning.json)

![Check the study for its finding, the FDA communication for the agency action and the dated label for its wording.](claim-sources.png)

## Follow the claim to its sources

The saved brief concludes that the STAR-RA finding alone cannot establish a change in FDA policy. Under **Cross-source interpretation**, expand the citations to see what the draft relied on. In the JSON, this is the `synthesis` entry under `claims`.

| Evidence in the saved brief | What to check in the original |
| --- | --- |
| **STAR-RA**, January 13, 2022 | The observational study reports cardiovascular outcomes in people with rheumatoid arthritis receiving routine care. Its conclusion describes an overall result and a separate finding in a group with cardiovascular risk factors. [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/35027405/) |
| **ORAL Surveillance**, January 27, 2022 | The brief cites this randomized trial separately under **Research evidence**. The abstract describes the population it studied, including the age and cardiovascular risk criteria. [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/35081280/) |
| **FDA safety communication**, September 1, 2021 | The agency's **What is FDA doing?** section states that it required revisions to the boxed warning. The claim about what FDA did can be checked against the agency's own words. [FDA communication](https://www.fda.gov/drugs/drug-safety-and-availability/fda-requires-warnings-about-increased-risk-serious-heart-related-events-cancer-blood-clots-and-death) |
| **Xeljanz prescribing information**, version 56, effective November 10, 2026 | The boxed warning and section 5.4 document cardiovascular warnings in the label version used by the run. [DailyMed label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cf74ba2f-afc5-4baa-8594-979c889a5831) · [Indexed version record](../app/data/source-manifest.json) |

The saved draft asks the reviewer to check whether the FDA issued any later communication addressing STAR-RA. The prepared collection contains one FDA communication. [Saved review questions](../reports/examples/fda-warning.json)

## See what happens when sources are missing

The warning example uses **November 15, 2026** as its source cutoff and was run on November 16. The cutoff uses dates in the source manifest. The following saved examples ask the same safety-brief question at two earlier cutoffs.

| Choose in the demo | What the saved run returned |
| --- | --- |
| **What was available in 2021?** | At **December 31, 2021**, only the FDA communication in this collection qualifies. The draft includes FDA claims and leaves the research and label sections without supported claims. [Saved 2021 run](../reports/examples/history-2021.json) |
| **What if no sources qualify?** | At **December 31, 2020**, none of the indexed documents qualifies. The run reports insufficient evidence and publishes zero claims. [Saved 2020 run](../reports/examples/no-evidence.json) |

The cutoff compares dates on the four prepared snapshots. Reconstructing the historical record would require a broader search and historical versions of the source documents.

[Back to the project README](../README.md)
