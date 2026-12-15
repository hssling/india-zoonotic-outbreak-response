"""Label-only screen. IDs below index the locked study 36 spelling inventory from zero."""
import re
import pandas as pd
from .imports import ROOT, S, KEY, require, run as import_rows
from .states import canonical_state

# Disease, exact rows in the frozen spelling inventory, public source and PDF page.
GROUPS = {
    'Japanese encephalitis': ([14,134,158,304,416,477], 'JE14 p8'),
    'Leptospirosis': ([15,91,141,269,279,360], 'LEP15 p12'),
    'Scrub typhus': ([16,97,123,145,198], 'Z25 pp12,223 and OH23 p35'),
    'Rabies': ([18,36,125,179,219], 'Z25 p206'),
    'West Nile fever': ([33,110,253], 'Z25 pp99-100'),
    'Mpox': ([43,76,84,147,216,375,456], 'Z25 p187'),
    'Kyasanur Forest disease': ([44,214,248,277], 'Z25 pp93-96'),
    'Anthrax': ([46,54,129,140,267,321,387], 'Z25 p62'),
    'CCHF': ([49,80,90,113,148,154,212,302,350], 'CCHF25 pp3-4'),
    'Brucellosis': ([74,265], 'Z25 p116'),
    'Nipah virus disease': ([77,190,202,366,367], 'Z25 p192'),
    'Trichinellosis': ([284], 'TRI p1'),
    'Avian influenza': ([292], 'Z25 pp110-111'),
    'Lyme disease': ([326], 'Z25 pp173-174'),
}
SPECIAL = {
    'Scrub typhus': 'National zoonosis classification and rodent-associated ecology. Review indirect linkage.',
    'Trichinellosis': 'Proposed correction of Trichenellosis. WHO describes an animal source.',
    'Lyme disease': 'Proposed correction of Lymes Disease. Indian reports and animal reservoir described.',
    'Mpox': 'Recognised animal route. Human spread also possible. No route inferred for an ID.',
}
MIXED = {164,189,209,215,222,235,259,263,266,271,297,308,314,318,320,332,346,371,382,394,411,413,461,468}
BORDER = {
    'chandipur|chpv':('Chandipura','Z25 pp70-74','Vector evidence alone. Vertebrate source unresolved.'),
    'hepatitise|hepatitse':('Hepatitis E','HEV Transmission','No genotype or evidence of the zoonotic form in the label.'),
    'salmonell':('Salmonellosis','Z25 p12','Label does not separate typhoidal from non-typhoidal disease.'),
    'leishman|kala.?zar':('Leishmaniasis','Z25 p157','Indian reservoir context and form uncertain.'),
    'trypanosom':('Trypanosomiasis','Z25 pp229-232','Form unspecified. Review before attributing an animal cycle.'),
    'melioido|meliodo':('Melioidosis','Z25 pp179-182','Environmental infection possible. No specific animal link in label.'),
    'crim':('CCHF fragment','CCHF25 p1','Truncated disease label.'),
}
GUIDE = 'Study 13 design, sec. 3'


def dictionary(labels):
    reference = pd.read_csv(S/'data/disease_review.csv',keep_default_na=False)
    require(labels.name.tolist()==reference.name.tolist(), 'Spelling inventory order')
    mapped = {i:(k,src) for k,(rows,src) in GROUPS.items() for i in rows}
    output=[]
    for i,r in enumerate(labels.itertuples()):
        z=re.sub('[^a-z]','',r.name.lower())
        suspected = int(bool(re.search('suspect|probable|provisional',z) or '?' in r.name))
        canonical,src,decision,reason = '',GUIDE,'exclude','No single named zoonosis established by the label screen.'
        if i in mapped:
            canonical,src=mapped[i]
            decision='include'
            reason=SPECIAL.get(canonical,'Named disease with a documented animal route relevant to India.')
        elif i in (81,236,351):
            decision,reason='unresolved','Syndrome or JE. A single diagnosis cannot be assigned.'
        elif 'bite' in z:
            decision,reason='exposure','Exposure without a named zoonosis.'
        elif i in MIXED or i in {
            40,47,64,68,82,116,126,146,176,180,191,207,211,221,226,230,233,234,239,
            244,245,260,264,273,275,285,232,311,312,315,317,398,422,435,447,322,324,325,345,354,383,386,414,419,430,
            432,436,439,441,451,452,453,455,458,459,465,469,470,471,472,476,478}:
            decision,reason='mixed','Multiple or compound labels. No single assignment.'
        else:
            for pat,(d,s,why) in BORDER.items():
                if re.search(pat,z):
                    canonical,src,decision,reason=d,s,'unresolved',why
                    break
            else:
                for pat,s in [('deng|dengu','Z25 pp83-84'),('chik|chickung','Z25 pp75-76'),('zika','Z25 pp107-108')]:
                    if re.search(pat,z) and 'pox' not in z:
                        src,reason=s,'Vector transmission alone does not establish an Indian animal cycle.'
                        break
                if re.search('influenza|swineflu|h1n1|h3n2|covid',r.name,re.I):
                    src,reason='Z25 pp110,123','No specific animal-associated form established by this label.'
        output.append([f'L{i+1:03}',r.name,r.n_appearances,canonical,decision,suspected,reason,src])
    return pd.DataFrame(output,columns=['label_id','name','appearances','canonical','decision','suspected','reason','source'])


def first_reports(entries, labels, states):
    e=entries.copy()
    conflicts=e.groupby(KEY).disease.transform('nunique').gt(1)
    e=e[~e.id.isin(e.loc[conflicts,'id'])].copy()
    e['order']=e.section.map({'current':0,'late':1,'follow_up':2})
    require(e.order.notna().all(),'Unknown report section')
    e=e.sort_values(['report_year','report_week','order','source_row'])
    e['changed']=e.groupby('id').disease.transform('nunique').gt(1)
    e['n_appearances']=e.groupby('id').id.transform('size')
    f=e.drop_duplicates('id').merge(labels.drop(columns='appearances'),how='left',
                                   left_on='disease',right_on='name',validate='m:1')
    require(f.decision.notna().all(),'Unknown label')
    parts=f.id.str.split('/')
    f['year_mismatch']=parts.str[2].astype(int)!=f.report_year
    f['follow_up_start']=f.section.eq('follow_up')
    col=f.state_col.map(canonical_state)
    prefix=parts.str[0].map(states)
    f['state']=col.fillna(prefix)
    f['state_conflict']=col.notna() & prefix.notna() & col.ne(prefix)
    f['district_raw']=f.district
    chunks=f.district.str.split(re.compile(r'\s*(?:,|;|\band\b)\s*',re.I))
    f['district']=chunks.str[0].str.strip().str.replace(r'\s+',' ',regex=True).str.title()
    f['multi_district']=chunks.str.len().gt(1)
    f['unknown_geo']=f.state.isna() | f.district.isin(['','Nr','Na','-','Unknown'])
    return f.drop(columns=['order','name'])


def run():
    e=import_rows()
    labels=dictionary(pd.read_csv(S/'data/disease_review.csv',keep_default_na=False))
    states=pd.read_csv(S/'data/state_codes.csv').set_index('prefix').state.to_dict()
    f=first_reports(e,labels,states)
    require(len(f)==15729 and not f.id.eq('TN/PUD/2025/02/29').any(),'Quarantine drift')
    e[~e.id.isin(f.id)].to_csv(ROOT/'data_local/quarantine.csv',index=False)
    labels.to_csv(ROOT/'data/disease_dictionary.csv',index=False)
    f.to_csv(ROOT/'data_local/first_reports.csv',index=False)
    f.groupby(['decision','canonical'],dropna=False).size().rename('ids').reset_index().to_csv(
        ROOT/'outputs/flow.csv',index=False)
    return f
