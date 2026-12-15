"""Proposals for author hold 1. No mask is approved in this module."""
import pandas as pd
from .imports import ROOT, require
from .cohort import GROUPS
from .sources import sources, failed_searches

DOMAINS=['notification','participation','enquiry','control','joint follow-up']
# Scope evidence can inform classification. It cannot impose an action retrospectively.
SEARCH={
 'Anthrax':('Z25 pp62-69, ID20 p181','WAN','The manual supports collaboration. Distinguish prevention in livestock from a response to a human report.'),
 'Avian influenza':('AI21, AI24, OH23 p28','WAI','Animal outbreak guidance has its own trigger. A human label alone cannot establish an affected flock.'),
 'Brucellosis':('Z25 pp116-122, ID20 pp180-181','WBR','Animal programme activities do not automatically follow every reported human cluster. WHO book retrieval failed.'),
 'CCHF':('CCHF25 pp3-4,9, ID20 p105','WCC','Consultation on animal measures is an option. No general animal control obligation inferred.'),
 'Japanese encephalitis':('JE06 p17, JE14 pp26-27,96','WJE','An explicit host assessment appears in the investigation steps and the report form.'),
 'Kyasanur Forest disease':('KFD pp5-6, OH23 pp29,78-80','WHO India joint guidance OH23','An undated alert cannot set an earlier start. Box 27 supplies examples.'),
 'Leptospirosis':('LEP15 pp12-13, LEP26 pp1-2, OH23 pp78-79','WLP','Seasonal prevention and illustrative joint strategies do not establish a universal incident response. WHO handbook retrieval failed.'),
 'Lyme disease':('Z25 pp173-178','WLY','Isolated reports in India. No separate national outbreak response instruction located.'),
 'Mpox':('MP22 pp4-5,13, MP24','WMP, MPCIF p11, MPOP p11','An exposure history in a human case form does not document an animal-side enquiry.'),
 'Nipah virus disease':('Z25 pp192-195, NIP26 p5','WNI','Explicit alert in January 2026. Do not backdate it.'),
 'Rabies':('NAP21 pp80-81,88-90, ID20 p181','WRA','Joint participation is distinct from tracing the source animal under an event-specific trigger.'),
 'Scrub typhus':('SCR24 p8, ID20 pp105,180-181','WHO India joint guidance OH23','Environmental management alone cannot satisfy an animal action.'),
 'Trichinellosis':('Z25 contents pp9-10, ID20 pp180-181','TRI p1','WHO supports the zoonotic classification. No distinct national response instruction found.'),
 'West Nile fever':('Z25 pp99-103','WWN','Background surveillance is different from an action triggered by a particular human report.'),
}
NAMED={'CCHF','Kyasanur Forest disease','Scrub typhus','Leptospirosis'}
# Keep the launch week itself separate. 2020 has no verified month for ID20.
def periods(d):
    spans=[(201701,201952),(202001,202053),(202101,202341),(202342,202342),(202343,202638)]
    if d=='Rabies':
        spans[2:3]=[(202101,202138),(202139,202139),(202140,202341)]
    if d=='Nipah virus disease':
        spans[-1:]=[(202343,202552),(202601,202605),(202606,202638)]
    return spans


def decision(d,start,domain):
    def cell(status,src,page,actor,passage,reason,trigger='',review=''):
        return [status,src,page,actor,passage,reason,trigger,review]
    def gap(src,loc,why,review=''):
        return cell('insufficient',src,loc,'','',why,'',review)
    if domain=='enquiry' and d=='Japanese encephalitis':
        return cell('routine','JE14','PDF 27, 96 (AESF-10)','Investigating team',
                    'Assessment for presence of reservoir host',
                    'Look for an assessment of local animal hosts. A history alone does not qualify.')
    if d=='Rabies' and domain=='enquiry':
        if start==202139:
            return gap('NAP21','PDF 89, section 10.3 C(i)','Launch week overlaps the report interval.','Transition')
        if start>=202140:
            return cell('conditional','NAP21','PDF 89, section 10.3 C(i)','Health team',
                        'Follow up of the suspected source',
                        'Evidence of source animal follow-up is required. A reported bite alone cannot earn credit.',
                        'Neurological illness with a bite history or death following an animal bite.','Trigger')
    if d=='Rabies' and domain=='participation' and start>=202140:
        return cell('routine','NAP21','PDF 80-81, animal sector','Animal health team',
                    'joint investigations whenever there are human Rabies cases',
                    'The national plan directly links animal-sector participation to human cases.')
    if d=='Nipah virus disease' and domain=='notification' and start>=202606:
        return cell('routine','NIP26','PDF 5, animal health alert','Health team',
                    'animal husbandry departments should be alerted',
                    'The January 2026 alert explicitly covers suspected human activity.')
    if domain=='participation' and start>=202101:
        return cell('routine','ID20','PDF 180-181, Animal Husbandry','Veterinary and health teams',
                    'Outbreak investigations of zoonotic diseases will be carried out jointly',
                    'An explicit IDSP investigation role applies across eligible zoonoses. Require actual involvement.',
                    review='Shared scope')
    if domain=='notification' and d in {'Anthrax','Rabies'} and start>=202101:
        return cell('routine','ID20','PDF 181, Animal Husbandry','IDSP and Animal Husbandry',
                    'particularly related to Anthrax and Rabies',
                    'The two services are asked to exchange event information. Review whether periodic sharing suffices.',
                    review='Reporting interval')
    if domain=='control' and d in NAMED and start>=202101:
        return cell('conditional','ID20','PDF 105, Zoonotic Disease Outbreaks','District response team',
                    'safe disposal of dead body including animals',
                    'Count documented animal-side management of the event. A death report alone is insufficient.',
                    'Death of an animal linked to this event, recorded independently of the response.','Trigger')
    if domain=='notification' and start>=202343:
        return cell('routine','OH23','PDF 54 sec 6.2.4, 69 sec 7.1.1.12, 111 B2.1','District health office',
                    'cross notification (Fig. 7) between sectors should take place',
                    'Propose routine cross-sector notice under sec 6.2.4 and Annex X. Sec 7.1.1.12 uses permissive wording for human-first detection.',
                    review='Conflicting wording')
    if domain=='joint follow-up' and start>=202343:
        return cell('routine','OH23','PDF 111, Annex X B2.4','Health and veterinary officers',
                    'Review & Monitor of outbreak reports and containment measures',
                    'Joint review is explicitly assigned. Require an actual shared review or update. A first visit alone is insufficient.',
                    review='Timing of follow-up')
    if start==202001 and (domain=='participation' or (domain=='notification' and d in {'Rabies','Anthrax'})
                           or (domain=='control' and d in NAMED)):
        return gap('ID20','PDF 1, 105, 180-181','Only the revision year is known. Do not backdate.','Transition')
    if start==202342 and domain in {'notification','joint follow-up'}:
        return gap('OH23','PDF 54, 111 and EVENT p1','Launch falls within the week.','Transition')
    if start>=202343 and d in {'Leptospirosis','Kyasanur Forest disease'} and domain=='enquiry':
        return gap('OH23','PDF 78-80, sec 7.2 and Box 27','Animal surveillance and reservoir enquiries are examples rather than universal instructions.','Optional example')
    if start>=202343 and domain in {'enquiry','control'}:
        return gap('OH23','PDF 78, 111, Annex X B2','General joint measures do not specify a disease-appropriate animal action for every human event.','Shared scope')
    return gap(SEARCH[d][0].split()[0].rstrip(','),'Search log, '+d,
               'No dated direction established for this domain in this interval. Background or later editions cannot supply it.')


COLUMNS=['cell_id','canonical','start','end','domain','status','source','locator','actor','passage','reason','trigger','review']


def matrix():
    rows=[]
    for d in sorted(GROUPS):
        for start,end in periods(d):
            for domain in DOMAINS:
                rows.append([f'A{len(rows)+1:03}',d,start,end,domain,*decision(d,start,domain)])
    return pd.DataFrame(rows,columns=COLUMNS)


def verify_cells(t):
    require(t.cell_id.is_unique and set(t.canonical)==set(GROUPS),'Disease coverage')
    require(set(t.status)<={'routine','conditional','insufficient','not applicable'},'Invalid status')
    require(t.status.eq('conditional').equals(t.trigger.fillna('').ne('')),'Trigger error')
    require(t.loc[t.status.isin(['routine','conditional']),['source','locator','actor','passage','reason']].fillna('').ne('').all().all(),'Missing evidence')
    for d in GROUPS:
        g=t[t.canonical==d]
        require(sorted(zip(g.start,g.end,g.domain))==sorted((s,e,k) for s,e in periods(d) for k in DOMAINS),'Missing or overlapping domain')
        for year in range(2017,2027):
            for week in range(1,39 if year==2026 else 54 if year==2020 else 53):
                require(sum(s<=100*year+week<=e for s,e in periods(d))==1,'Invalid interval')


def opportunities(first,cells):
    verify_cells(cells)
    f=first[first.decision=='include'][['id','canonical','report_year','report_week']].copy()
    f['week']=f.report_year*100+f.report_week
    joined=f.merge(cells,on='canonical')
    joined=joined[joined.week.between(joined.start,joined.end)]
    require(len(joined)==len(f)*5 and not joined.duplicated(['id','domain']).any(),'Incorrect mask')
    mask=joined.assign(routine=joined.status.eq('routine'),conditional=joined.status.eq('conditional'))
    b=mask.groupby(['canonical','id'])[['routine','conditional']].any()
    b['conditional_only']=b.conditional & ~b.routine
    b['neither']=~b.conditional & ~b.routine
    return b.drop(columns='conditional').groupby(level=0).sum().reset_index()


def run():
    reg=sources()
    t=matrix()
    require(set(t.source)<=set(reg.source),'Unknown source')
    first=pd.read_csv(ROOT/'data_local/first_reports.csv',keep_default_na=False)
    o=opportunities(first,t)
    log=[[d,n,w,'Reviewed',r,'2026-12-15'] for d,(n,w,r) in SEARCH.items()]+list(failed_searches())
    pd.DataFrame(log,columns=['topic','national_or_file','WHO_or_URL','result','interpretation','date']).to_csv(ROOT/'data/search_log.csv',index=False)
    reg.to_csv(ROOT/'data/sources.csv',index=False)
    t.to_csv(ROOT/'data/expected_actions.csv',index=False)
    o.to_csv(ROOT/'outputs/opportunities.csv',index=False)
    return o
