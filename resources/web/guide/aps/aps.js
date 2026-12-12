// APslicer : « Ton imprimante est-elle modifiée ? » à la fin de l'assistant.
// Non -> « Terminer ». Oui -> « Suivant », une question par écran (extrudeur, firmware, palpeur, buse), « Retour » partout.
// À la fin, les choix sont envoyés à APslicer, qui adapte l'imprimante choisie une fois l'assistant fermé.
var etape = 0;
var choix = { modifiee: 0, extruder: 0, firmware: 0, probe: 0, nozzle: 0 };

function etapes() {
	return [
		{ cle: "modifiee", titre: T("aps_mods_title", "Is your printer modified?"),
		  aide: T("aps_mods_help", "For example another extruder, Klipper firmware, a levelling probe or another nozzle. APslicer then adapts the settings."),
		  options: [T("aps_mods_no", "No, it is original"), T("aps_mods_yes", "Yes, it is modified")] },
		{ cle: "extruder", titre: T("aps_extruder", "Extruder"),
		  aide: T("aps_extruder_help", "Direct drive: the motor sits on the print head. Bowden: the motor is on the frame and pushes the filament through a tube."),
		  options: [T("aps_original", "Original (unchanged)"), "Direct Drive", "Bowden"] },
		{ cle: "firmware", titre: T("aps_firmware", "Firmware"),
		  aide: T("aps_firmware_help", "The program inside the printer's board. Klipper also needs a small computer (Raspberry Pi, Sonic Pad…)."),
		  options: [T("aps_original", "Original (unchanged)"), "Klipper", "Marlin 2", "RepRapFirmware"] },
		{ cle: "probe", titre: T("aps_probe", "Levelling probe"),
		  aide: T("aps_probe_help", "A probe (BLTouch, CR Touch…) measures the bed before each print."),
		  options: [T("aps_original", "Original (unchanged)"), T("aps_added", "Added")] },
		{ cle: "nozzle", titre: T("aps_nozzle", "Nozzle diameter"),
		  aide: T("aps_nozzle_help", "Layer heights follow the nozzle: from 25 % to 75 % of its diameter."),
		  options: [T("aps_original", "Original (unchanged)"), "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"] }
	];
}

function OnInit() {
	TranslatePage();
	try { var s = sessionStorage.getItem("aps_choix"); if (s) choix = JSON.parse(s); } catch (e) {}
	Afficher();
}

function Afficher() {
	var liste = etapes(), e = liste[etape];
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
	var tSend = { sequence_id: Math.round(new Date() / 1000), command: "apslicer_mods",
	              data: { modifiee: choix.modifiee, extruder: choix.extruder, firmware: choix.firmware, probe: choix.probe, nozzle: choix.nozzle } };
	SendWXMessage(JSON.stringify(tSend));
	var suite = "finish";
	try { suite = sessionStorage.getItem("aps_suite") || "finish"; } catch (e) {}
	if (suite === "plugin") { window.location.href = "../5/index.html"; return; }
	var fini = { sequence_id: Math.round(new Date() / 1000), command: "user_guide_finish", data: { action: "finish" } };
	SendWXMessage(JSON.stringify(fini));
}
