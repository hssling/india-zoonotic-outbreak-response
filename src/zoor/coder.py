"""Document mentions only. No source reader or external client in Phase 1."""
import json
import re
from functools import lru_cache
import jsonschema
from .imports import ROOT

VET=r'\b(?:veterinar\w*|animal (?:husbandry|health)|vet(?:s)?\b|livestock officer)'
ANIMAL=r'\b(?:animals?|dogs?|cats?|cattle|livestock|birds?|pigs?|monkeys?|pets?|poultry|herds?)\b'
DEATH=rf'(?:\bdead {ANIMAL}|{ANIMAL}\s+(?:(?:was|were|had|been|has|have)\s+)*(?:deaths?|died|found dead)\b)'
BITE=r'\b(?:bite|bitten|bit|bites)\b'
EVENT=r'\b(?:died|fatal|death|neurolog\w*|encephali\w*)\b'
NOTIFY=r'\b(?:notif\w*|informed|alerted|contacted|intimated|communicated|reported to|asked|requested)\b'
NOTICE=rf'(?:{VET}.{{0,45}}{NOTIFY}|{NOTIFY}.{{0,45}}{VET})'
JOIN=rf'(?:{VET}.{{0,65}}\b(?:join\w*|participat\w*|visit\w*|investigat\w*|attend\w*|involved|accompanied)\b|(?:joint visit|investigated|accompanied|visited).{{0,50}}{VET})'
ENQ=r'\b(?:trac\w*|inspect\w*|assess\w*|survey\w*|examined|investigated|checked)\b'
CONTROL=r'\b(?:removed|vaccinat\w*|isolated|dispos\w*|confined|treated)\b'
HUMAN=r'\b(?:(?:patients?|people|persons?|human cases?).{0,20}referred|referred.{0,18}(?:patients?|persons?|human cases?)|active case (?:search|finding)|house.to.house (?:search|survey))\b'
def directed(action):
    aux=r'(?:(?:was|were|are|is|will|be|been|has|have|being|not|to|planned|already|had)\s+)*'
    return rf'(?:{ANIMAL}\s+{aux}{action}|{action}\s+(?:of\s+)?(?:the\s+)?{ANIMAL}(?!\s+bites?\b))'


RULES={'notification':NOTICE,'participation':JOIN,
       'enquiry':directed(ENQ),
       'control':directed(CONTROL),
       'joint follow-up':rf'(?=.*(?:joint|both sectors|health and vet))(?=.*(?:{VET}|both sectors)).*(?:review\w*|follow.up|revisit\w*|joint update)',
       'human':HUMAN}
ACTION=['done','planned','not_done','silent','unclear','missing']
VALUES={k:ACTION for k in RULES}
VALUES.update({k:['present','absent','unknown','missing'] for k in ['animal_death','bite_event']})
VALUES['signal']=['before','timing_unknown','denied','response','unclear','silent','missing']


def redact(text):
    # Do not send this output anywhere without a local second check.
    return re.sub(r'(?i)\b[\w.+-]+@[\w.-]+\.\w+|\b\d[\d -]{7,}\d\b|\b(?:Mr|Mrs|Ms|Dr)\.?\s+[A-Z][a-z]+',
                  '[removed]',text)


def empty(value):
    return dict(value=value,start=None,end=None,reason='No supporting statement' if value!='missing' else 'Unreadable or failed')


def code(text):
    if not isinstance(text,str) or not text.strip():
        return {k:empty('missing') for k in VALUES}
    out={k:empty('unknown' if k in ('animal_death','bite_event') else 'silent') for k in VALUES}
    for match in re.finditer(r'[^.;!?\n]+[?]?',text):
        s=match[0].lower()
        has=lambda pattern: re.search(pattern,s) is not None
        def save(key,v):
            prev=out[key]['value']
            if prev==v or prev=='before' or (key=='signal' and prev=='timing_unknown' and v=='response'):
                return
            if key=='signal' and v=='response' and prev not in ('silent','response'):
                return
            if prev not in ('silent','unknown','response') and prev!=v:
                if key=='signal' and {prev,v}=={'before','timing_unknown'}:
                    v='before'
                else:
                    v='unclear' if 'unclear' in VALUES[key] else 'unknown'
            out[key]=dict(value=v,start=match.start(),end=match.end(),reason='Explicit clause')
        negative=has(r'\b(?:no|not|never|without|neither|failed to)\b')
        uncertain=has(r'\b(?:uncertain|unclear|possibly|unconfirmed)\b|\?')
        hits=[k for k,p in RULES.items() if has(p)]
        for k in hits:
            plan=has(r'\b(?:will|would|may|planned|recommended|pending|proposed|advised|to be|scheduled|expected)\b')
            if k!='notification':
                plan=plan or has(r'\b(?:asked|requested|invited)\b')
            v=('unclear' if uncertain or (negative and len(hits)>1) else
               'not_done' if negative else 'planned' if plan else 'done')
            save(k,v)
        response=bool(hits) or has(r'(?:investigation|survey|team|visit|enquiry).{0,25}(?:revealed|found|identified|detected)')
        death=has(DEATH)
        bite=has(BITE)
        exposure=has(ANIMAL) and has(r'\b(?:exposure|contact|ill|sick|abnormal|sighting|unwell)\b')
        if not response and not uncertain:
            if death:
                save('animal_death','absent' if negative else 'present')
            if bite and has(EVENT):
                save('bite_event','absent' if negative else 'present')
        if death or bite or exposure:
            timing=has(r'before (?:arrival|the team arrived|the visit)|prior to (?:arrival|the visit)')
            save('signal','response' if response else 'unclear' if uncertain else 'denied' if negative
                 else 'before' if timing else 'timing_unknown')
    return out


@lru_cache
def validator():
    return jsonschema.Draft202012Validator(json.loads((ROOT/'data/reader_schema.json').read_text()))


def read(text,fresh):
    """fresh gets only the cleared text. It must start a new context per attempt."""
    for _ in range(2):
        try:
            answer=fresh(text)
            validator().validate(answer)
            for item in answer.values():
                a,b=item['start'],item['end']
                if item['value'] in ('silent','unknown','missing') and a is None and b is None:
                    continue
                if not isinstance(a,int) or not isinstance(b,int) or not 0<=a<b<=len(text):
                    raise ValueError('Invalid evidence offsets')
            return answer
        except (jsonschema.ValidationError,ValueError,TimeoutError):
            pass
    return None


def reconcile(text,rule,ai,fresh):
    diff={k for k in VALUES if not rule or not ai or rule[k]['value']!=ai[k]['value']}
    third=read(text,fresh) if diff else None
    return {k:(third[k] if third else empty('missing')) if k in diff else rule[k] for k in VALUES}
