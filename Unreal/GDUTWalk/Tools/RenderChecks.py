"""Capture the real editor viewport with ticking enabled, including TSR warm-up."""
from pathlib import Path
import json,time,traceback,os,sys,math
import unreal as u

ROOT=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
OUT=ROOT.parent.parent/'views'/'UE5'
if os.environ.get('GDUT_TRIAL'):
    OUT=ROOT.parent.parent/'.work'/'recent'/os.environ['GDUT_TRIAL']
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'Tools'))
import World
metrics=ROOT/'Saved'/'GDUT-render.json'
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
keep=u.EditorPythonScripting
keep.set_keep_python_script_alive(True)
cat={'completed':False,'captures':[]}
queue=[('Campus','南门','SouthGate'),('Campus','图书馆','Library'),('Campus','全校','Aerial'),
       ('Campus','湖西步桥','Footbridge'),('Campus','中心田径场','Stadium'),
       ('Campus','团结湖东岸','EastBank'),('CampusEvening','南门','SouthGate_pm'),('CampusEvening','图书馆','Library_pm'),
       ('CampusEvening','广工通道','EastRoad_pm'),('CampusEvening','团结湖东岸','EastBank_pm')]
survey={}
if os.environ.get('GDUT_COMPARE'):
    for line in (ROOT/'SourceArt'/'photo-cameras.txt').read_text(encoding='utf8').splitlines():
        if line.strip():
            k,fields=line.split('~')
            survey[k]=list(map(float,fields.split(',')))
    queue=queue[:5]+[('Campus',k,'Match_'+k) for k in survey]+queue[5:]
    for k in ('Craft_WestApproach','Craft_CanopyGarden','Craft_ReadingHall','Craft_Reader','Craft_ArcFront','Craft_Lobby',
              'Form_res','Form_class','Form_foyer','Form_corner','Form_wingEntry','Form_eastone',
              'eastEntry','diningRoom','riceCounter','photoFourDoor','detailDorm','detailStudio','westGate','westExit','diner','front','high','shop','westroad','arch','portal',
              'west3Run','west3Well','west3Turn','west3Hall','west3Exit',
              'coolerRow','eastDoor','flower','libFront','fitness','lobby','path','north','shelf','hall','counter','junction','l2','maker',
              'foodCorner','counterBar','westGallery','westPrint','westMarket','west6End','westPaving',
              'mainEast','diningFour','foyerSix','westCard','parcel','retail','vbPath','cornerPatio',
              'eastWestGate','westNorthGate','westRiverGate','livingEast',
              'teaCounter','fruit6','lowerA','lowerB','print6','snack6',
              'marketTop','marketSide','teaWide','firstD','secondD','lowGreen',
              'riseGreen','macEntrance','mcTurn','gate3','sportW','parkCorner','parkDeck',
              'exhibitTheatre','sevenPrint','sevenFruit','bakery','mobile101','iceWest',
              'showcase','well','lightEast','college','coffee','greenCenter',
              'inside','rotA','linkA','passTech','longA',
              'techW','bridgeA','teaShot1','teaShot13','teaShot24','teaShot38',
              'teaShot53','teaShot72','teaShot86','roadShot58','roadShot82','roadShot122',
              'roadShot182','dShot35','dShot48','dShot72','dShot98','dShot121',
              'dShot145','dShot168','dShot182','dShot208',
              'posters7','stores7','optics7','service7',
              'throughDoor','arcWalk','ventMachine','palmEast','stairNorth','fusionCorner',
              'blueCross','coffeeLong','coffeeNorth','orangeRow','palmSteps','fusion','Aroom','benches','cafeShop','blueGate','rainStand',
              'staffShot75','staffShot155','staffShot193','fourShot67','fourShot94','fourShot119',
              'mxNorth','westSideSteps','timber','gateN6','cornerN','displayWest','sideHall',
              'firstDPillar','well2','vaultRun','parkTable','collegeRear','ringSign','ringLane','teacherBread','westCorner',
              'patriot','learner','lowerReturn','deck4'):
        if k in survey:queue.append(('CampusNight',k,'Match_'+k+'_night'))
# Use the real player origin and orientation for the launcher previews.
# Save previews independently from survey screenshots so either set can be rerun.
menu=os.environ.get('GDUT_PORTALS','')
if menu:
    entries=json.loads((ROOT/'SourceArt'/'starts.json').read_bytes())
    preview=[]
    for i,(label,(x,y,h,angle,pitch)) in enumerate(entries.items(),1):
        name='Walk_%02d'%i
        survey[name]=[x,y,h+1.66,angle,pitch,57.8]
        for level,suffix in [('Campus',''),('CampusEvening','_pm'),('CampusNight','_night')]:
            preview.append((level,name,name+suffix))
    if menu=='only':
        metrics=ROOT/'Saved'/'GDUT-preview.json'
        queue=preview
    else:queue.extend(preview)
    queue.sort(key=lambda p:p[0])
if os.environ.get('GDUT_SHOTS'):
    wanted=set(os.environ['GDUT_SHOTS'].split(','))
    queue=[s for s in queue if s[-1] in wanted]
    if len(queue)!=len(wanted):raise ValueError('Unknown screenshot name')
if os.environ.get('GDUT_RENDER_LIMIT'):
    queue=queue[:int(os.environ['GDUT_RENDER_LIMIT'])]
class Session:
    def __init__(self):
        self.queue=iter(queue)
        self.current=''
        self.wait=1
        self.task=None
        self.start=time.monotonic()
        self.phase='aim'
        self.handle=None
        self.path=None
    def save(self):
        metrics.write_text(json.dumps(cat,ensure_ascii=False,indent=2),encoding='utf8')
    def close(self):
        self.save()
        if self.handle:u.unregister_slate_post_tick_callback(self.handle)
        keep.set_keep_python_script_alive(False)
    def tick(self,dt):
        try:
            now=time.monotonic()
            if now-self.start>max(1200,len(queue)*21):raise TimeoutError('Timed out obtaining viewport render.')
            if self.phase=='aim':
                label,source,key=next(self.queue)
                if label!=self.current:
                    if not levels.load_level('/Game/GDUT/'+label):
                        raise RuntimeError('Missing map '+label)
                    self.current=label
                    if os.environ.get('GDUT_TRIAL'):
                        cat.setdefault('tuning',{})[label]=World.balance(label!='Campus',label.endswith('Night'))
                    world=editor.get_editor_world()
                    u.SystemLibrary.execute_console_command(world,'r.HighResScreenshotDelay 24')
                    u.SystemLibrary.execute_console_command(world,'r.SkyLight.RealTimeReflectionCapture.TimeSlice 0')
                if source in survey:
                    x,y,h,yaw,pitch,fov=survey[source]
                    self.camera=actors.spawn_actor_from_class(u.CameraActor,u.Vector(x*100,y*100,h*100),u.Rotator(roll=0,pitch=pitch,yaw=yaw-90))
                    comp=self.camera.get_component_by_class(u.CameraComponent)
                    comp.set_field_of_view(math.degrees(2*math.atan(math.tan(math.radians(fov)/2)*16/9)))
                else:
                    self.camera=next(actor for actor in actors.get_all_level_actors()
                                     if isinstance(actor,u.CameraActor) and actor.get_actor_label()==source)
                editor.set_level_viewport_camera_info(self.camera.get_actor_location(),self.camera.get_actor_rotation())
                self.path=(OUT/(key+'.png')).resolve()
                self.began=time.time()
                cat['phase']='warm-up '+key;self.save()
                self.wait=120 if cat['captures'] else 240
                self.phase='wait'
            elif self.phase=='wait':
                self.wait-=1
                if self.wait<0:
                    width=1600 if self.path.name.startswith('Walk_') else 2560
                    self.task=u.AutomationLibrary.take_high_res_screenshot(width,int(width*9/16),str(self.path),self.camera,delay=.6,force_game_view=True)
                    self.phase='shot'
                    # The first call blocks while UE builds distance fields.
                    # Begin the image write timeout after it returns.
                    self.requested=time.monotonic()
            elif self.phase=='shot':
                if self.path.is_file() and self.path.stat().st_mtime>=self.began-.05 and self.path.stat().st_size>15000:
                    cat['captures'].append(str(self.path))
                    if self.path.name.startswith(('Match_','Walk_')):actors.destroy_actor(self.camera)
                    self.phase='aim'
                    self.save()
                elif now-self.requested>90:raise TimeoutError('No image at '+str(self.path))
        except StopIteration:
            cat['completed']=True
            cat['phase']='done'
            self.close()
        except Exception:
            cat['error']=traceback.format_exc()
            self.close()
session=Session()
session.handle=u.register_slate_post_tick_callback(session.tick)
