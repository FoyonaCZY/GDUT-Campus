"""Install walking/jogging in the local copy of the UE 5.9 First Person graph.
The original Engine content and the Enhanced Input mapping stay unchanged.
"""
import unreal as u

CHARACTER='/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter'
MOVE_CLASS='/Script/Engine.CharacterMovementComponent'
NORMAL=168.
FAST=453.
LABEL='GDUT / Campus pace'

def link(a,b):
    if not a or not b or not a.is_valid() or not b.is_valid() or not a.try_create_connection(b):
        raise RuntimeError('Unable to connect movement graph pins')

def inspect():
    bp=u.EditorAssetLibrary.load_asset(CHARACTER)
    graph=u.BlueprintGraphEditor.get_graph_editor_by_name(bp,'EventGraph')
    values=[]
    for node in graph.list_all_nodes():
        if node.get_class().get_name()!='K2Node_VariableSet':continue
        pin=node.find_input_pin('MaxWalkSpeed')
        if pin and pin.is_valid():
            inputs=node.find_execute_pin().list_connected_pins()
            if len(inputs)==1:values.append([str(inputs[0].get_pin_name()),float(pin.get_pin_value())])
    return sorted(values)

def validate():
    rows=inspect()
    if ['Pressed',FAST] not in rows or ['Released',NORMAL] not in rows or ['then',NORMAL] not in rows:
        raise ValueError('Unexpected campus movement graph: '+repr(rows))
    return rows

def install():
    bp=u.EditorAssetLibrary.load_asset(CHARACTER)
    if not bp:raise RuntimeError('Missing UE First Person blueprint')
    graph=u.BlueprintGraphEditor.get_graph_editor_by_name(bp,'EventGraph')
    if inspect():return validate()
    available=list(map(str,graph.list_available_nodes([])))
    def create(suffix,x,y):
        # Category prefixes can be localised. The two stable action names
        # avoid binding any of the editor-only debug key events.
        name=next(n for n in available if n.endswith(suffix))
        obj=graph.create_node_from_name(name,u.Vector2D(x,y),[])
        if not obj:raise RuntimeError('Cannot add '+name)
        return obj
    bp.modify()
    start=create('|EventBeginPlay',-688,2304)
    shift=create('|KeyboardEvents|LeftShift',-688,2640)
    def set_speed(event,pin,value,y):
        target=graph.add_get_member_variable_node('CharacterMovement')
        setter=graph.add_set_member_variable_node('MaxWalkSpeed',MOVE_CLASS)
        target.set_node_pos(u.IntPoint(-384,y+124))
        setter.set_node_pos(u.IntPoint(64,y))
        if not setter.find_input_pin('MaxWalkSpeed').set_pin_value(str(value)):
            raise RuntimeError('Missing speed parameter')
        link(target.find_output_pin('CharacterMovement'),setter.find_self_pin())
        link(event.find_output_pin(pin),setter.find_execute_pin())
        return [target,setter]
    nodes=[start,shift]
    nodes+=set_speed(start,'then',NORMAL,2304)
    nodes+=set_speed(shift,'Pressed',FAST,2640)
    nodes+=set_speed(shift,'Released',NORMAL,2920)
    graph.add_comment_to_nodes(LABEL,nodes,62)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    errors=graph.list_nodes_with_errors()
    if errors:raise RuntimeError('Invalid walking graph: '+repr([n.get_name()for n in errors]))
    result=validate()
    if not u.EditorAssetLibrary.save_loaded_asset(bp,False):raise RuntimeError('Cannot save movement graph')
    return result
