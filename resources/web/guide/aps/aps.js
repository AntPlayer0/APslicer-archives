// APslicer : « Ton imprimante est-elle modifiée ? » à la fin de l'assistant.
// Non -> « Terminer ». Oui -> « Suivant », une question par écran, « Retour » partout. Chaque question a un choix
// « Autre » avec une précision libre (référence exacte), et un dernier écran pour des notes libres.
// Les questions et leur ordre sont les mêmes que dans src/slic3r/GUI/APslicerMods.hpp (apslicer_questions).
// À la fin, les choix sont envoyés à APslicer, qui adapte l'imprimante choisie une fois l'assistant fermé.
var etape = 0;
var choix = { modifiee: 0, extruder: 0, hotend: 0, firmware: 0, macros: 0, motion: 0, probe: 0, nozzle: 0,
              extruder_txt: "", hotend_txt: "", firmware_txt: "", macros_txt: "", motion_txt: "", probe_txt: "", notes: "" };

function etapes() {
	var o = T("aps_original", "Original (unchanged)"), autre = T("aps_other", "Other");
	var l = [
		{ cle: "modifiee", titre: T("aps_mods_title", "Is your printer modified?"),
		  aide: T("aps_mods_help", "For example another extruder, Klipper firmware, a levelling probe or another nozzle. APslicer then adapts the settings."),
		  options: [T("aps_mods_no", "No, it is original"), T("aps_mods_yes", "Yes, it is modified")] },
		{ cle: "extruder", texte: true, titre: T("aps_extruder", "Extruder"),
		  aide: T("aps_extruder_help", "Direct drive: the motor sits on the print head. Bowden: the motor is on the frame and pushes the filament through a tube."),
		  options: [o, "Direct Drive", "Bowden", autre] },
		{ cle: "hotend", texte: true, titre: T("aps_hotend", "Hotend (print head)"),
		  aide: T("aps_hotend_help", "The part that melts the filament. A high-flow hotend can print faster; its limit is set in the filament settings."),
		  options: [o, T("aps_hotend_std", "Standard (V6, MK8…)"), T("aps_hotend_hf", "High flow (Volcano, CHT, Rapido…)"), autre] },
		{ cle: "firmware", texte: true, titre: T("aps_firmware", "Firmware"),
		  aide: T("aps_firmware_help", "The program inside the printer's board. Klipper also needs a small computer (Raspberry Pi, Sonic Pad…)."),
		  options: [o, "Klipper", "Marlin 2", "RepRapFirmware", autre] },
		{ cle: "macros", texte: true, titre: T("aps_macros", "Klipper start and end macros"),
		  aide: T("aps_macros_help", "Only for Klipper. Many profiles start with PRINT_START and end with PRINT_END. If your printer.cfg does not have these macros, the print cannot start: choose the universal start."),
		  options: [T("aps_macros_keep", "Do not change"), T("aps_macros_have", "My printer.cfg has PRINT_START and PRINT_END"),
		            T("aps_macros_universal", "I don't know / no macros: universal start"), T("aps_macros_other", "My macro has another name")],
		  // seulement si le firmware est d'origine (il peut déjà être Klipper) ou Klipper
		  visible: function () { return choix.firmware === 0 || choix.firmware === 1; } },
		{ cle: "motion", texte: true, titre: T("aps_motion", "Frame and motion"),
		  aide: T("aps_motion_help", "For example linear rails, or a reinforced frame (Anet A8 to AM8, aluminium extrusions). Noted in the printer's notes; speeds are not raised automatically."),
		  options: [o, T("aps_rails", "Linear rails"), T("aps_frame", "Reinforced frame"), T("aps_rails_frame", "Linear rails and reinforced frame"), autre] },
		{ cle: "probe", texte: true, titre: T("aps_probe", "Levelling probe"),
		  aide: T("aps_probe_help", "A probe (BLTouch, CR Touch…) measures the bed before each print."),
		  options: [o, T("aps_probe_added", "Added (BLTouch, CR Touch…)"), autre] },
		{ cle: "nozzle", titre: T("aps_nozzle", "Nozzle diameter"),
		  aide: T("aps_nozzle_help2", "Layer heights follow the nozzle: from 20 % to 75 % of its diameter."),
		  options: [o, "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"] },
		{ cle: "notes", libre: true, titre: T("aps_notes_title", "Anything else?"),
		  aide: T("aps_notes_help", "Optional: other modifications or exact part references. They are saved in the printer's notes."), options: [] }
	];
	return l.filter(function (e) { return !e.visible || e.visible(); });
}

function OnInit() {
	TranslatePage();
	try { var s = sessionStorage.getItem("aps_choix"); if (s) choix = Object.assign(choix, JSON.parse(s)); } catch (e) {}
	Afficher();
}

function Afficher() {
	var liste = etapes();
	if (etape >= liste.length) etape = liste.length - 1;
	var e = liste[etape];
	$("#ApsTitre").text(e.titre);
	$("#ApsEtape").text(etape === 0 ? "" : T("aps_step", "Step %s of %s", etape, liste.length - 1));
	$("#ApsAide").text(e.aide);
	var zone = $("#ApsChoix").empty();
	e.options.forEach(function (texte, i) {
		var ligne = $('<label class="ApsChoix"><input type="radio" name="aps"></label>');
		ligne.append($("<span></span>").text(texte));
		if (choix[e.cle] === i) { ligne.addClass("Choisi"); ligne.find("input").prop("checked", true); }
		ligne.on("click", function () { choix[e.cle] = i; Garder(); Afficher(); });
		zone.append(ligne);
	});
	if (e.texte || e.libre) {
		var cle = e.libre ? e.cle : e.cle + "_txt";
		if (e.texte) zone.append($('<div class="ApsDetail TextS2"></div>').text(T("aps_details", "Details or exact reference (optional, for \"Other\"):")));
		var champ = e.libre ? $('<textarea class="ApsTexte" rows="4"></textarea>') : $('<input class="ApsTexte" type="text">');
		champ.val(choix[cle] || "");
		champ.on("input", function () { choix[cle] = $(this).val(); Garder(); });
		zone.append(champ);
	}
	var fin = (etape === 0 && choix.modifiee === 0) || etape === liste.length - 1;
	$("#AcceptBtn").text(fin ? T("finish", "Finish") : T("next", "Next"));
}

function Garder() { try { sessionStorage.setItem("aps_choix", JSON.stringify(choix)); } catch (e) {} }

function Retour() {
	if (etape > 0) { etape--; Afficher(); }
	else window.history.back();
}

function Suivant() {
	var liste = etapes();
	var fin = (etape === 0 && choix.modifiee === 0) || etape === liste.length - 1;
	if (!fin) { etape++; Afficher(); return; }
	if (!(choix.firmware === 0 || choix.firmware === 1)) choix.macros = 0; // question cachée : ne rien changer
	var tSend = { sequence_id: Math.round(new Date() / 1000), command: "apslicer_mods", data: choix };
	SendWXMessage(JSON.stringify(tSend));
	var suite = "finish";
	try { suite = sessionStorage.getItem("aps_suite") || "finish"; } catch (e) {}
	if (suite === "plugin") { window.location.href = "../5/index.html"; return; }
	var fini = { sequence_id: Math.round(new Date() / 1000), command: "user_guide_finish", data: { action: "finish" } };
	SendWXMessage(JSON.stringify(fini));
}
