extends PanelContainer
# F01 laboratory UX only. No country pack, eligibility decision, save or world creation.
signal closed
var step := 0
var draft: Dictionary = {}
var title_label: Label
var progress: Label
var description: Label
var content: VBoxContainer
var next_button: Button
var back_button: Button
var error_label: Label
var given: LineEdit
var surname: LineEdit
var age: SpinBox
var profession: OptionButton
var difficulty: OptionButton
var ambition: OptionButton
var scenario: OptionButton
var affiliation: OptionButton
var education: OptionButton
var experience: SpinBox
var social: OptionButton
var skill: OptionButton
var archetype: OptionButton
var variant_choice: OptionButton
var personality_text: Label
var profile_catalog: Dictionary
const EDUCATION = ["Non précisé","Secondaire","Formation professionnelle","Supérieur"]
const SOCIAL = ["Non précisé","Vie associative","Réseau professionnel","Engagement de quartier","Réseau limité"]
const SKILLS = ["Non précisé","Communication","Gestion et organisation","Analyse économique","Droit et institutions","Négociation"]
const AXIS_NAMES = {"openness":"Ouverture","conscientiousness":"Conscience professionnelle","extraversion":"Extraversion","agreeableness":"Agréabilité","neuroticism":"Sensibilité émotionnelle"}

const PROFESSIONS = ["Salarié","Entrepreneur","Étudiant","Profession libérale","Sans activité"]
const DIFFICULTIES = ["Facile · militant implanté","Normal · citoyen engagé","Difficile · réseau limité","Expert · aides réduites"]
const AMBITIONS = ["Mandat local","Engagement civique","Responsabilité partisane"]
const PATHS = ["Adhésion à un parti","Projet de fondation d'un parti","Indépendant","À décider"]
const SCENARIOS = ["Asteria · contemporain (fiction)"]

func _ready() -> void:
    profile_catalog = JSON.parse_string(FileAccess.get_file_as_string("res://data/character-profile/profiles.json"))
    assert(profile_catalog.status=="FICTIONAL_RESEARCH_PREVIEW_ONLY")
    var style := StyleBoxFlat.new()
    style.bg_color = Color("#14232c")
    style.border_color = Color("#dfbf83")
    style.set_border_width_all(1)
    style.content_margin_left = 24
    style.content_margin_right = 24
    style.content_margin_top = 18
    style.content_margin_bottom = 18
    add_theme_stylebox_override("panel",style)
    var stack := VBoxContainer.new()
    stack.add_theme_constant_override("separation",10)
    add_child(stack)
    progress = Label.new()
    progress.modulate = Color("#dfbf83")
    stack.add_child(progress)
    title_label = Label.new()
    title_label.add_theme_font_size_override("font_size",28)
    stack.add_child(title_label)
    description = Label.new()
    description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    stack.add_child(description)
    var scroll := ScrollContainer.new()
    scroll.custom_minimum_size = Vector2(0,320)
    scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
    scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
    stack.add_child(scroll)
    content = VBoxContainer.new()
    content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    content.add_theme_constant_override("separation",8)
    scroll.add_child(content)
    error_label = Label.new()
    error_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    error_label.modulate = Color("#f2a59a")
    stack.add_child(error_label)
    var row := HBoxContainer.new()
    stack.add_child(row)
    back_button = Button.new()
    back_button.pressed.connect(back)
    row.add_child(back_button)
    var spacer := Control.new()
    spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    row.add_child(spacer)
    next_button = Button.new()
    next_button.pressed.connect(advance)
    row.add_child(next_button)
    hide()

func begin() -> void:
    draft = {"scenario":0,"given":"","surname":"","age":30,"profession":0,"education":0,"experience":0,"social":0,"skill":0,"archetype":0,"variant":0,"personality":{},"difficulty":1,"ambition":0,"affiliation":3,"initial_status":"CITIZEN_NO_MANDATE","world_created":false,"lab_only":true}
    step = 0
    render_step()
    show()

func label(text: String) -> void:
    var l := Label.new()
    l.text = text
    l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    content.add_child(l)

func line(title: String,value: String) -> LineEdit:
    label(title)
    var e := LineEdit.new()
    e.max_length = 60
    e.text = value
    content.add_child(e)
    return e

func options(title: String,items: Array,index: int) -> OptionButton:
    label(title)
    var o := OptionButton.new()
    o.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    for item in items: o.add_item(item)
    o.select(index)
    content.add_child(o)
    return o

func render_step() -> void:
    for node in content.get_children():
        content.remove_child(node)
        node.queue_free()
    error_label.text = ""
    progress.text = "STATECRAFT  /  APERÇU FICTIF  /  %d SUR 6" % (step+1)
    back_button.text = "Fermer" if step==0 else "Précédent"
    next_button.text = "Continuer" if step<5 else "Terminer l'aperçu"
    match step:
        0:
            title_label.text = "Votre point de départ"
            description.text = "Scénario de démonstration indépendant du pays consulté. Aucune époque réelle n'est disponible sans pack qualifié."
            scenario = options("Époque et scénario",SCENARIOS,int(draft.scenario))
            label("Vous commencez comme citoyen, sans fonction publique ni mandat.")
            label("Le briefing institutionnel réel sera fourni par le pack pays.")
        1:
            title_label.text = "Qui êtes-vous ?"
            description.text = "Créez un personnage fictif. L'âge saisi ne constitue pas une validation d'éligibilité."
            given = line("Prénom",draft.given)
            surname = line("Nom",draft.surname)
            label("Âge (paramètre de démonstration)")
            age = SpinBox.new()
            age.min_value = 18
            age.max_value = 100
            age.step = 1
            age.value = int(draft.age)
            content.add_child(age)
            profession = options("Situation professionnelle",PROFESSIONS,int(draft.profession))
        2:
            title_label.text = "Votre parcours"
            description.text = "Décrivez le passé de votre personnage. Ces choix sont des intentions de profil, pas des bonus calculés."
            education = options("Formation",EDUCATION,int(draft.education))
            label("Années d'expérience professionnelle (aperçu)")
            experience = SpinBox.new()
            experience.min_value = 0
            experience.max_value = maxi(0,int(draft.age)-18)
            experience.step = 1
            experience.value = mini(int(draft.experience),int(experience.max_value))
            content.add_child(experience)
            social = options("Milieu relationnel",SOCIAL,int(draft.social))
            skill = options("Domaine de compétence envisagé",SKILLS,int(draft.skill))
        3:
            title_label.text = "Votre personnalité"
            description.text = "Archétypes fictifs, non psychométriques. Le modèle OCEAN existant génère des profils variables ; aucune action du joueur n'est interdite par ses traits."
            var types: Array = ["Ne pas définir"]
            types.append_array(profile_catalog.archetypes)
            archetype = options("Archétype de départ (facultatif)",types,int(draft.archetype))
            variant_choice = options("Variante de profil",["Variante A","Variante B"],int(draft.variant))
            personality_text = Label.new()
            personality_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
            content.add_child(personality_text)
            archetype.item_selected.connect(func(_i): refresh_personality())
            variant_choice.item_selected.connect(func(_i): refresh_personality())
            refresh_personality()
        4:
            title_label.text = "Construire votre trajectoire"
            description.text = "L'ambition est révisable. Le niveau de difficulté ne modifie aucune règle de candidature."
            difficulty = options("Difficulté",DIFFICULTIES,int(draft.difficulty))
            ambition = options("Première ambition",AMBITIONS,int(draft.ambition))
            affiliation = options("Voie politique envisagée",PATHS,int(draft.affiliation))
            label("Adhésion, reconnaissance d'un parti et indépendance restent soumises aux règles du futur scénario.")
        5:
            title_label.text = "Votre histoire commence ici"
            description.text = "Récapitulatif du brouillon uniquement. Aucun monde ni mandat ne sera créé."
            label("%s %s · %d ans" % [draft.given,draft.surname,draft.age])
            label(PROFESSIONS[int(draft.profession)]+" · "+EDUCATION[int(draft.education)]+" · "+str(draft.experience)+" ans d’expérience")
            label(SOCIAL[int(draft.social)]+" · "+SKILLS[int(draft.skill)])
            label("Personnalité : "+("non définie" if draft.personality.is_empty() else str(draft.personality.archetype)+" · profil OCEAN fictif"))
            label(SCENARIOS[int(draft.scenario)])
            label(DIFFICULTIES[int(draft.difficulty)])
            label(AMBITIONS[int(draft.ambition)]+" · "+PATHS[int(draft.affiliation)])
            label("Statut : citoyen sans mandat. Éligibilité : non évaluée.")

func profile_choice() -> Dictionary:
    if archetype.selected<=0: return {}
    var type: String = profile_catalog.archetypes[archetype.selected-1]
    var seed: int = int(profile_catalog.seeds[variant_choice.selected])
    var generated: Dictionary = profile_catalog.profiles[str(seed)][type]
    return {"archetype":type,"seed":seed,"traits":generated.traits.duplicate(true),"coefficients":generated.coefficients.duplicate(true),"source_sha256":profile_catalog.source_sha256,"status":"RESEARCH_PREVIEW_ONLY"}

func refresh_personality() -> void:
    var p := profile_choice()
    variant_choice.disabled = p.is_empty()
    if p.is_empty():
        personality_text.text = "Aucun profil imposé. Les traits seront définis par le futur scénario."
        return
    var lines := PackedStringArray()
    for axis in profile_catalog.axes:
        lines.append("%s : %d / 100" % [AXIS_NAMES[axis],int(p.traits[axis])])
    personality_text.text = "\n".join(lines)+"\nValeurs simulées, ni diagnostic ni score de compétence."

func collect() -> bool:
    match step:
        0:
            draft.scenario = scenario.selected
        1:
            var first := given.text.strip_edges()
            var last := surname.text.strip_edges()
            if first.is_empty() or last.is_empty():
                error_label.text = "Renseignez le prénom et le nom du personnage."
                return false
            draft.given = first
            draft.surname = last
            draft.age = int(age.value)
            draft.experience = mini(int(draft.experience),maxi(0,int(draft.age)-18))
            draft.profession = profession.selected
        2:
            draft.education = education.selected
            draft.experience = int(experience.value)
            draft.social = social.selected
            draft.skill = skill.selected
        3:
            draft.archetype = archetype.selected
            draft.variant = variant_choice.selected
            draft.personality = profile_choice()
        4:
            draft.difficulty = difficulty.selected
            draft.ambition = ambition.selected
            draft.affiliation = affiliation.selected
    return true

func advance() -> void:
    if not collect(): return
    if step==5:
        discard()
        return
    step += 1
    render_step()

func back() -> void:
    if step==0:
        discard()
        return
    # Going back from an invalid required field must remain possible.
    if step==1 and (given.text.strip_edges().is_empty() or surname.text.strip_edges().is_empty()):
        draft.given = given.text.strip_edges()
        draft.surname = surname.text.strip_edges()
    else:
        if not collect(): return
    step -= 1
    render_step()

func discard() -> void:
    hide()
    draft.clear()
    closed.emit()

func qualify() -> void:
    begin()
    advance()
    assert(step==1)
    advance()
    assert(step==1 and not error_label.text.is_empty())
    back()
    assert(step==0)
    advance()
    given.text = "Camille"
    surname.text = "Moreau"
    age.value = 34
    profession.select(1)
    advance()
    assert(step==2)
    education.select(3)
    experience.value = 12
    social.select(2)
    skill.select(5)
    advance()
    assert(step==3 and profile_choice().is_empty())
    archetype.select(1)
    variant_choice.select(0)
    refresh_personality()
    var first := profile_choice()
    assert(first.traits.size()==5 and first.status=="RESEARCH_PREVIEW_ONLY")
    variant_choice.select(1)
    refresh_personality()
    var second := profile_choice()
    assert(first.seed!=second.seed and first.traits!=second.traits)
    assert(second.traits==profile_catalog.profiles[str(second.seed)][second.archetype].traits)
    advance()
    assert(step==4 and draft.personality==second)
    difficulty.select(3)
    affiliation.select(1)
    advance()
    assert(step==5 and draft.initial_status=="CITIZEN_NO_MANDATE")
    assert(draft.world_created==false and draft.age==34 and draft.difficulty==3)
    assert(draft.experience==12 and draft.skill==5 and draft.education==3)
    back()
    assert(step==4 and difficulty.selected==3 and affiliation.selected==1)
    back()
    assert(step==3 and profile_choice()==second)
    advance()
    advance()
    assert(step==5)
