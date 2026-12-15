"""Source ledger. Raw PDF and HTML files never enter the repository."""
import hashlib
import json
import re
from pathlib import Path
import pandas as pd
from .imports import ROOT, T, require

NATIONAL = {
    'ID20':'idsp_tot_manual_2020', 'Z25':'ncdc_zdphi_manual_2025',
    'NAP21':'napre_2021','LEP15':'ncdc_leptospirosis_national_guidelines_2015',
    'LEP26':'ncdc_leptospirosis_advisory_do_2026_06','NIP26':'ncdc_cd_alert_nipah',
    'CCHF25':'ncdc_cd_alert_cchf_2025_10','AI24':'ncdc_cd_alert_avian_influenza_h5n1',
    'SCR24':'ncdc_cd_alert_scrub_typhus','KFD':'ncdc_cd_alert_kfd',
    'JE14':'ncvbdc_nppcja_operational_guidelines_2014','JE06':'ncvbdc_aes_surveillance_guidelines_2006',
    'AI21':'dahd_avian_influenza_action_plan_2021', 'MP22':'mohfw_mpox_management_guidelines_2022',
    'MP24':'ncdc_cd_alert_mpox_2024','OH23':'ncdc_technical_guidance_zoonotic_disease',
    'SS23':'ncdc_sssz_operational_guidelines_2023','NOHP':'ncdc_nohp_pcz_operational_guidelines',
}
EDITIONS = {'OH23':'17 Oct 2023 launch (EVENT p1)','NAP21':'28 Sep 2021 launch (PIB)',
            'NIP26':'Jan 2026','KFD':'Undated, background only','AI24':'Oct 2024','SCR24':'Aug 2024',
            'NOHP':'Undated, background only','MP22':'2022','SS23':'2023'}
EXTRA = {
    'EVENT':('epi.pdf','NCDC','National Conclave on Augmented Zoonotic Diseases Surveillance at Human Wildlife Interface, p. 112','Jan 2025'),
    'PIB':('rabies_launch.html','PIB India','Launch of the National Action Plan for dog mediated Rabies Elimination','28 Sep 2021'),
    'TRI':('who_trich.pdf','WHO','Trichinellosis (Trichinosis)','Undated fact sheet'),
    'MPCIF':('who_mpox.pdf','WHO','Mpox case investigation form','v4, Dec 2022'),
    'MPOP':('who_mpox_guide.pdf','WHO','Mpox operational planning guidance','Nov 2022'),
}
for key,file,title,date in [
    ('HEV','hepe','Hepatitis E','28 Jul 2026'), ('WJE','je','Japanese encephalitis','6 Aug 2024'),
    ('WBR','bruc','Brucellosis','29 Jul 2020'),('WWN','west','West Nile virus','25 Nov 2026'),
    ('WLE','leish','Leishmaniasis','12 Jan 2023'), ('WAI','avian','Zoonotic influenza','21 Jan 2026'),
    ('WMP','mpox','Mpox','26 Aug 2024'), ('WNI','nipah','Nipah virus','29 Jan 2026'),
    ('WCC','cchf','Crimean-Congo haemorrhagic fever','20 Feb 2025'),('WRA','rabies','Rabies','17 Sep 2026'),
    ('WLY','lyme','Vector-borne diseases','26 Sep 2024'),('WAN','anthrax','Anthrax Q&A, WHO Europe','18 Nov 2016'),
    ('WLP','lepto','Leptospirosis outbreak toolbox','Web edition, undated'),
    ('WDE','dengue','Dengue','21 Aug 2025'),('WCH','chik','Chikungunya','14 Apr 2025'),('WZI','zika','Zika virus','6 Nov 2025')
]:
    EXTRA[key]=('who_'+file+'.html','WHO',title,date)


def sources():
    register=pd.read_csv(T/'data/source_register.csv',keep_default_na=False).set_index('source_id')
    out=[]
    for key,sid in NATIONAL.items():
        r=register.loc[sid]
        digest=hashlib.sha256((T/r.local_file).read_bytes()).hexdigest()
        require(digest==r.sha256, key+' changed')
        out.append([key,r.owner,r.title,EDITIONS.get(key,r.version_date),r.url,r.access_date,digest,
                    'study12/'+r.local_file])
    for key,(name,owner,title,edition) in EXTRA.items():
        path=ROOT/'data_raw'/name
        url,status,size,digest=json.loads(path.with_suffix(path.suffix+'.json').read_text())
        body=path.read_bytes()
        require(status==200 and len(body)==size and hashlib.sha256(body).hexdigest()==digest,key)
        out.append([key,owner,title,edition,url,'2026-12-15',digest,'data_raw/'+name])
    frame=pd.DataFrame(out,columns=['source','issuer','title','edition','url','accessed','sha256','location'])
    prior=ROOT/'data/sources.csv'
    if prior.exists():
        old=pd.read_csv(prior,keep_default_na=False).set_index('source')
        require(old.sha256.to_dict()==frame.set_index('source').sha256.to_dict(),'Changed source register')
    return frame


def failed_searches():
    for p in sorted((ROOT/'data_raw').glob('*.json')):
        info=json.loads(p.read_text())
        if len(info)>4 or len(info)<4:
            yield ['Source retrieval',p.name[:-5],info[0],str(info[1]),'No use as action evidence','2026-12-15']
