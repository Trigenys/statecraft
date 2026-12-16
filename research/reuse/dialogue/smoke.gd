extends SceneTree
func _initialize() -> void:
    call_deferred("run")
func run() -> void:
    var manager=root.get_node("DialogueManager")
    var resource=manager.create_resource_from_text("~ start\nConseiller: Quel dossier examiner ?\n- Budget\n\tConseiller: Examiner le budget.\n- Services publics\n\tConseiller: Examiner les services.\n=> END")
    assert(resource!=null)
    var line=await resource.get_next_dialogue_line("start")
    assert(line.character=="Conseiller" and line.responses.size()==2)
    var next_id: String=line.responses[0].next_id
    var selected=await resource.get_next_dialogue_line(next_id)
    assert(selected.text=="Examiner le budget.")
    var resumed=await resource.get_next_dialogue_line(next_id)
    assert(resumed.text==selected.text)
    var other=await resource.get_next_dialogue_line(line.responses[1].next_id)
    assert(other.text=="Examiner les services.")
    print("STATECRAFT_DIALOGUE_BRANCH_OK")
    quit(0)
