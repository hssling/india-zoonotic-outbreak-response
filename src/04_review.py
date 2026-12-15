"""Generate the local, outcome-free review payload from public proposals."""
import json
import pandas as pd
from zoor.imports import ROOT
from zoor.guidance import verify_cells


def read(name):
    return pd.read_csv(ROOT/name,keep_default_na=False)


items=[
 ['R1','Disease scope','Keep the 14 proposed diseases. Check L285 and L327, scrub typhus and mpox. Review exclusion of dengue despite its priority listing. Leave unspecified forms and the AES/JE labels unresolved.','Labels and Search'],
 ['R2','Joint investigation','Apply the explicit IDSP joint investigation role to eligible zoonoses from 2021, including diseases outside its example list. Require veterinary involvement.','ID20 pp 37, 180–181'],
 ['R3','Notification','For anthrax and rabies, accept two-way information sharing as an expectation from 2021. For other diseases use the cross-sector provision from 2023 W43 despite softer wording for human-first detection.','ID20 p 181. OH23 pp 54, 69, 111'],
 ['R4','Joint follow-up','Include joint monitoring from 2023 W43. This concerns later review by two sectors. A first report may precede it. Mark Revise to restrict it to the all-appearances analysis.','OH23 p 111, B2.4'],
 ['R5','Animal enquiry','For Japanese encephalitis require evidence of a local host assessment. For rabies apply the bite and illness or death trigger from 2021 W40. Human exposure history alone earns no credit.','JE14 pp 27, 96. NAP21 p 89'],
 ['R6','Animal control','For CCHF, KFD, scrub typhus and leptospirosis, require an independently reported, linked animal death before assessing the specified animal action. Exclude general prevention and optional examples.','ID20 p 105. OH23 pp 78–80'],
 ['R7','Dates and gaps','Keep unknown periods unscored. Use the week after each dated launch. For year-only ID20, begin in 2021. Keep insufficient evidence separate from inapplicability.','EVENT p 1, PIB and Actions'],
 ['R8','Batch decision','Approve the scope, five domain definitions and dated table together, or list corrections by A or L number. A blank decision leaves the batch pending. This review gives no authority to publish.','All tabs'],
]
definitions=[
 ['Notification','A message, referral or request sent to animal health about this event. Contact does not establish participation.'],
 ['Participation','A veterinary or animal-health professional actually joins the investigation. A general response team reference is insufficient.'],
 ['Enquiry','An explicit assessment of animals, their status or local hosts. A human history alone is insufficient.'],
 ['Control','A documented measure directed at animals in this event. Exclude general education, ordinary vector control and planned activity.'],
 ['Joint follow-up','A subsequent review or update involving both sectors. Do not infer this from an initial joint visit.'],
]


def main():
    records={}
    for name,path in [('Actions','data/expected_actions.csv'),('Labels','data/disease_dictionary.csv'),
                      ('Sources','data/sources.csv'),('Search','data/search_log.csv'),('Coverage','outputs/opportunities.csv')]:
        frame=read(path)
        if name=='Actions':
            verify_cells(frame)
        records[name]=frame.to_dict('records')
    records['items']=items
    records['definitions']=definitions
    (ROOT/'data_local').mkdir(exist_ok=True)
    (ROOT/'data_local/review.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    main()
