"""Run actual pinned Neighborly classes in an isolated offline research environment.
No settlement simulation or owner-authority writes are introduced into Statecraft.
"""
import argparse,json
from pathlib import Path
from neighborly.simulation import Simulation
from neighborly.config import SimulationConfig
from neighborly.loaders import load_characters,load_skills
from neighborly.plugins import default_traits
from neighborly.helpers.character import create_character
from neighborly.helpers.relationship import get_relationship,has_relationship
from neighborly.helpers.stats import get_stat
from neighborly.systems import InitializeSettlementSystem
from neighborly.life_event import LifeEvent,EventRole,PersonalEventHistory
from neighborly.components.character import Character
REV='1303cee0b8c404b1e3cf439e5c1a4b74d5e4ffe3'
class CareerExperience(LifeEvent):
    def execute(self):pass
    @classmethod
    def instantiate(cls,subject,**kwargs):return None
def build(data):
    sim=Simulation(SimulationConfig(seed='42'))
    load_characters(sim,data/'characters.json')
    load_skills(sim,data/'skills.json')
    default_traits.load_plugin(sim)
    sim.world.system_manager.get_system(InitializeSettlementSystem).set_active(False)
    sim.initialize()
    a=create_character(sim.world,'farmer');b=create_character(sim.world,'merchant');c=create_character(sim.world,'person')
    assert not has_relationship(a,b) and not has_relationship(b,a)
    ab=get_relationship(a,b)
    assert has_relationship(a,b) and not has_relationship(b,a)
    ba=get_relationship(b,a)
    assert ab is not ba and get_relationship(a,b) is ab
    get_stat(ab,'reputation').base_value=35
    get_stat(ba,'reputation').base_value=-20
    assert get_stat(ab,'reputation').value==35
    assert get_stat(ba,'reputation').value==-20
    assert not has_relationship(a,c)
    event=CareerExperience(sim.world,[EventRole('actor',a,True),EventRole('colleague',b,True)],kind='fictional-professional-meeting')
    event.dispatch()
    assert event in list(a.get_component(PersonalEventHistory).history)
    assert event in list(b.get_component(PersonalEventHistory).history)
    assert event not in list(c.get_component(PersonalEventHistory).history)
    # Stable adapter IDs, not Neighborly process-local IDs, and no fabricated relationship reciprocity.
    return {'status':'FICTIONAL_SOCIAL_RESEARCH_ONLY','source_revision':REV,'actors':[{'id':'a','name':'Camille','background':'farmer'},{'id':'b','name':'Morgan','background':'merchant'},{'id':'c','name':'Sacha','background':'person'}],'directed_relationships':[{'owner':'a','target':'b','reputation':int(get_stat(ab,'reputation').value)},{'owner':'b','target':'a','reputation':int(get_stat(ba,'reputation').value)}],'life_events':[{'kind':event.data['kind'],'timestamp':str(event.timestamp),'participants':['a','b'],'observers':['a','b']}],'mandates':[]}
def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    first=build(a.source/'tests/data');second=build(a.source/'tests/data')
    assert first==second
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'social-preview.json').write_text(json.dumps(first,indent=2,ensure_ascii=False),encoding='utf-8')
    print('STATECRAFT_NEIGHBORLY_OK',len(first['actors']),len(first['directed_relationships']))
if __name__=='__main__':main()
