END_GAMES = {
    "Favorite Zoo", "Conservation Zoo", "Large Animal Zoo", "Small Animal Zoo", "Research Zoo", 
    "Architectural Zoo", "Naturalists' Zoo", "Sponsored Zoo", "Diverse Species Zoo", "Climbing Park", 
    "Aquatic Park", "Designer Zoo", "Specialized Habitat Zoo", "Specialized Species Zoo", 
    "Catered Picnic Areas", "Accessible Zoo", "International Zoo"
}
BASE_PROJECT_REWARDS = {
    "Snapping", "2-size", "5 Money", "Worker", "12 Money", "3 X Token"
}
UNIVERSITY_MAP = {
    "fac-rep-hand": "Handsize",
    "fac-science-rep": "Science + 2 Rep",
    "fac-science-science": "2 Science",
    "fac-science-marine": "Species - Fish",
    "fac-science-bird": "Species - Bird",
    "fac-science-reptile": "Species - Reptile",
    "fac-science-predator": "Species - Predator",
    "fac-science-herbivore": "Species - Herbivore",
    "fac-science-primate": "Species - Primate",
}
BASE_CONS = {
    "SPECIES DIVERSITY", "HABITAT DIVERSITY", "AFRICA", "AMERICAS", "AUSTRALIA", "ASIA", "EUROPE", 
    "PRIMATES", "REPTILES", "PREDATORS", "HERBIVORES", "BIRDS", "SEA ANIMALS"
}
BASE_CONS_4CP = {
    "AUSTRALIA", "EUROPE", "PRIMATES", "REPTILES", "PREDATORS", "HERBIVORES", "BIRDS", "SEA ANIMALS"
}
BASE_CONS_3CP = {
    "SPECIES DIVERSITY", "HABITAT DIVERSITY", "AFRICA", "AMERICAS", "ASIA"
}
RELEASES = {
    "BAVARIAN FOREST NATIONAL PARK", "YOSEMITE NATIONAL PARK", "ANGTHONG NATIONAL PARK",
    "SERENGETI NATIONAL PARK", "BLUE MOUNTAINS NATIONAL PARK", "SAVANNA",
    "LOW MOUNTAIN RANGE", "BAMBOO FOREST", "SEA CAVE", "JUNGLE"
}
BREEDING = {
    "BIRD BREEDING PROGRAM", "PREDATOR BREEDING PROGRAM", "REPTILE BREEDING PROGRAM",
    "HERBIVORE BREEDING PROGRAM", "PRIMATE BREEDING PROGRAM"
}
MANAGEMENT = {
    "PREDATOR MANAGEMENT PLAN", "BIRD MANAGEMENT PLAN", "REPTILE MANAGEMENT PLAN", 
    "HERBIVORE MANAGEMENT PLAN", "PRIMATE MANAGEMENT PLAN", "SEA ANIMAL MANAGEMENT PLAN"
}
OTHER_PROJECTS = {
    "AQUATIC", "GEOLOGICAL", "SMALL ANIMALS", "LARGE ANIMALS", "RESEARCH"
}

def parse_log(log_data, map_info):
    logs = log_data["logs"]
    found_p1_starting_strength, found_p2_starting_strength = False, False
    p1_id, p2_id = log_data["players"][0]["id"], log_data["players"][1]["id"]
    p1_name, p2_name = log_data["players"][0]["name"], log_data["players"][1]["name"]
    table_id = int(logs[0]["table_id"])
    if table_id not in map_info:
        return None, None
    end_game_triggered = False
    p1_cp, p2_cp = 0, 0
    p1_appeal, p2_appeal = 0, 0
    round = 1
    p1_info = {
        "player": p1_name,
        "table_id": table_id,
        "has_round_1_release": False,
        "round_1_release": None,
        "has_round_1_upgrade": False,
        "round_1_upgrade": [],
        "first_upgrade": None,
        "second_upgrade": None,
        "third_upgrade": None,
        "fourth_upgrade": None,
        "played_animals": [],
        "played_sponsors": [],
        "played_projects": [],
        "project_rewards": [],
        "base_project_1": None,
        "base_project_2": None,
        "base_project_3": None,
        "first_draft": None,
        "second_draft": None,
        "endgame_scores": [],
        "endgame_from_sponsors": [],
        "cp_history": [],
        "appeal_history": [],
        "pack_history": [],
        "discarded_endgame": [],
        "2cp_worker": False,
        "small_aquarium_built": 0,
        "large_aquarium_built": 0,
        "petting_zoo_built": 0,
        "reptile_house_built": 0,
        "aviary_built": 0,
        "1_size_enclosure_built": 0,
        "2_size_enclosure_built": 0,
        "3_size_enclosure_built": 0,
        "4_size_enclosure_built": 0,
        "5_size_enclosure_built": 0,
        "display_cards": [],
        "cards_drawn": [],
        "break_history": [],
        "animals_action_history": [],
        "sponsors_action_history": [],
        "association_action_history": [],
        "build_action_history": [],
        "cards_action_history": [],
    }
    p2_info = {
        "player": p2_name,
        "table_id": table_id,
        "has_round_1_release": False,
        "round_1_release": None,
        "has_round_1_upgrade": False,
        "round_1_upgrade": [],
        "first_upgrade": None,
        "second_upgrade": None,
        "third_upgrade": None,
        "fourth_upgrade": None,
        "played_animals": [],
        "played_sponsors": [],
        "played_projects": [],
        "project_rewards": [],
        "base_project_1": None,
        "base_project_2": None,
        "base_project_3": None,
        "first_draft": None,
        "second_draft": None,
        "endgame_scores": [],
        "endgame_from_sponsors": [],
        "cp_history": [],
        "appeal_history": [],
        "pack_history": [],
        "discarded_endgame": [],
        "2cp_worker": False,
        "small_aquarium_built": 0,
        "large_aquarium_built": 0,
        "petting_zoo_built": 0,
        "reptile_house_built": 0,
        "aviary_built": 0,
        "1_size_enclosure_built": 0,
        "2_size_enclosure_built": 0,
        "3_size_enclosure_built": 0,
        "4_size_enclosure_built": 0,
        "5_size_enclosure_built": 0,
        "display_cards": [],
        "cards_drawn": [],
        "break_history": [],
        "animals_action_history": [],
        "sponsors_action_history": [],
        "association_action_history": [],
        "build_action_history": [],
        "cards_action_history": [],
    }
    
    prev_line, prev_prev_line = None, None
    doing_project = False
    current_project_reward = {}
    for move, log in enumerate(logs):
        for idx, line in enumerate(log["data"]):
            # Starting actions for MW
            if line["type"] == "setupActionCards":
                if line["args"]["player_id"] == p1_id:
                    for action_card in line["args"]["action_cards"]:
                        action = action_card["name"].lower()
                        p1_info[f"{action.capitalize()}_Action_Card_Number"] = action_card["number"]
                        p1_info[f"{action}_starting_strength"] = action_card["strength"]
                        found_p1_starting_strength = True
                elif line["args"]["player_id"] == p2_id:
                    for action_card in line["args"]["action_cards"]:
                        action = action_card["name"].lower()
                        p2_info[f"{action.capitalize()}_Action_Card_Number"] = action_card["number"]
                        p2_info[f"{action}_starting_strength"] = action_card["strength"]
                        found_p2_starting_strength = True
            # Starting actions for base
            elif line["type"] == "gameStateChange" and line["args"]["type"] == "activeplayer" and line["args"]["args"] and "strengths" in line["args"]["args"]:
                if not found_p1_starting_strength and line["args"]["active_player"] == p1_id:
                    for idx, action in enumerate(["build", "cards", "animals", "association", "sponsors"]):
                        p1_info[f"{action.capitalize()}_Action_Card_Number"] = 0
                        p1_info[f"{action}_starting_strength"] = line["args"]["args"]["strengths"][str(idx + 1)]
                    found_p1_starting_strength = True
                elif not found_p2_starting_strength and line["args"]["active_player"] == p2_id:
                    for idx, action in enumerate(["build", "cards", "animals", "association", "sponsors"]):
                        p2_info[f"{action.capitalize()}_Action_Card_Number"] = 0
                        p2_info[f"{action}_starting_strength"] = line["args"]["args"]["strengths"][str(idx + 6)]
                    found_p2_starting_strength = True
            # End game
            elif line["type"] == "pDrawCards" and line["log"].endswith("from the deck (scoring cards)"):
                if "endgame" not in p1_info:
                    p1_info["endgame"] = [line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"], line["args"]["card_names"]["args"]["card_name_1"]["args"]["card_name"]]
                else:
                    p2_info["endgame"] = [line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"], line["args"]["card_names"]["args"]["card_name_1"]["args"]["card_name"]]
            # Starting hand
            elif line["type"] == "pDrawCards":
                if "opening_cards" not in p1_info and line["args"]["player_id"] == p1_id:
                    p1_info["opening_cards"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
                elif "opening_cards" not in p2_info and line["args"]["player_id"] == p2_id:
                    p2_info["opening_cards"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
            # Starting keep and discard
            elif line["type"] == "pDiscardCards":
                if "opening_discard" not in p1_info and line["args"]["player_id"] == p1_id:
                    p1_info["opening_discard"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
                    p1_info["opening_keep"] = list(set(p1_info["opening_cards"]) - set(p1_info["opening_discard"]))
                elif "opening_discard" not in p2_info and line["args"]["player_id"] == p2_id:
                    p2_info["opening_discard"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
                    p2_info["opening_keep"] = list(set(p2_info["opening_cards"]) - set(p2_info["opening_discard"]))
            # Card upgrades
            elif line["type"] == "upgradeCard":
                if line["args"]["player_id"] == p1_id:
                    if not p1_info["first_upgrade"]:
                        p1_info["first_upgrade"] = line["args"]["action_card_type"]
                    elif not p1_info["second_upgrade"]:
                        p1_info["second_upgrade"] = line["args"]["action_card_type"]
                    elif not p1_info["third_upgrade"]:
                        p1_info["third_upgrade"] = line["args"]["action_card_type"]
                    elif not p1_info["fourth_upgrade"]:
                        p1_info["fourth_upgrade"] = line["args"]["action_card_type"]
                    if round == 1:
                        p1_info["has_round_1_upgrade"] = True
                        p1_info["round_1_upgrade"].append(line["args"]["action_card_type"])
                elif line["args"]["player_id"] == p2_id:
                    if not p2_info["first_upgrade"]:
                        p2_info["first_upgrade"] = line["args"]["action_card_type"]
                    elif not p2_info["second_upgrade"]:
                        p2_info["second_upgrade"] = line["args"]["action_card_type"]
                    elif not p2_info["third_upgrade"]:
                        p2_info["third_upgrade"] = line["args"]["action_card_type"]
                    elif not p2_info["fourth_upgrade"]:
                        p2_info["fourth_upgrade"] = line["args"]["action_card_type"]
                    if round == 1:
                        p2_info["has_round_1_upgrade"] = True
                        p2_info["round_1_upgrade"].append(line["args"]["action_card_type"])
            # Check round 1 release
            elif line["type"] == "releaseAnimal":
                if round == 1:
                    if line["args"]["player_id"] == p1_id:
                        p1_info["has_round_1_release"] = True
                        p1_info["round_1_release"] = line["args"]["card_name"]
                    elif line["args"]["player_id"] == p2_id:
                        p2_info["has_round_1_release"] = True
                        p2_info["round_1_release"] = line["args"]["card_name"]
            # Animals
            elif line["type"] == "buyAnimal" and line["args"]["card"]["location"] != "rescueStation":
                if line["args"]["player_id"] == p1_id:
                    p1_info["played_animals"].append({
                        "animal": line["args"]["card_name"],
                        "round": round,
                        "cost": line["args"]["amount_money"],
                        "from_display": line["args"]["fromDisplay"],
                        "order": len(p1_info["played_animals"]) + 1,
                        "move": move,
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["played_animals"].append({
                        "animal": line["args"]["card_name"],
                        "round": round,
                        "cost": line["args"]["amount_money"],
                        "from_display": line["args"]["fromDisplay"],
                        "order": len(p2_info["played_animals"]) + 1,
                        "move": move,
                    })
            # Sponsors
            elif line["type"] == "playSponsor":
                if line["args"]["player_id"] == p1_id:
                    p1_info["played_sponsors"].append({
                        "sponsor": line["args"]["card_name"],
                        "round": round,
                        "order": len(p1_info["played_sponsors"]) + 1,
                        "from_display": line["args"]["fromDisplay"],
                        "move": move,
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["played_sponsors"].append({
                        "sponsor": line["args"]["card_name"],
                        "round": round,
                        "order": len(p2_info["played_sponsors"]) + 1,
                        "from_display": line["args"]["fromDisplay"],
                        "move": move,
                    })
            # Enclosures
            elif line["type"] == "buyBuilding":
                if line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "size-1":
                    p1_info["1_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "size-2":
                    p1_info["2_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "size-3":
                    p1_info["3_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "size-4":
                    p1_info["4_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "size-5":
                    p1_info["5_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "petting-zoo":
                    p1_info["petting_zoo_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "small-aquarium":
                    p1_info["small_aquarium_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "large-aquarium":
                    p1_info["large_aquarium_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "reptile-house":
                    p1_info["reptile_house_built"] += 1
                elif line["args"]["player_id"] == p1_id and line["args"]["building"]["type"] == "large-bird-aviary":
                    p1_info["aviary_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "size-1":
                    p2_info["1_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "size-2":
                    p2_info["2_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "size-3":
                    p2_info["3_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "size-4":
                    p2_info["4_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "size-5":
                    p2_info["5_size_enclosure_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "petting-zoo":
                    p2_info["petting_zoo_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "small-aquarium":
                    p2_info["small_aquarium_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "large-aquarium":
                    p2_info["large_aquarium_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "reptile-house":
                    p2_info["reptile_house_built"] += 1
                elif line["args"]["player_id"] == p2_id and line["args"]["building"]["type"] == "large-bird-aviary":
                    p2_info["aviary_built"] += 1
            # Check 2cp worker
            elif line["type"] == "slideMeeples" and line["log"] == "${player_name} gains a new Association worker" and prev_line["type"] == "takeBonus" and "source" not in prev_line["args"]:
                if line["args"]["player_id"] == p1_id:
                    p1_info["2cp_worker"] = True
                elif line["args"]["player_id"] == p2_id:
                    p2_info["2cp_worker"] = True
            # Break history
            elif line["type"] == "advanceBreak":
                if line["args"]["player_id"] == p1_id:
                    p1_info["break_history"].append({
                        "round": round,
                        "n": line["args"]["n"],
                        "break": line["args"]["break"],
                        "triggered_break": line["args"]["break"] == line["args"]["maxBreak"]
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["break_history"].append({
                        "round": round,
                        "n": line["args"]["n"],
                        "break": line["args"]["break"],
                        "triggered_break": line["args"]["break"] == line["args"]["maxBreak"]
                    })
            # 5cp and 8cp bonus
            elif line["type"] == "takeBonus":
                if "5cp_bonus" not in p1_info:
                    if len(line["args"]["remove"]):
                        bonus_1_str = f'{line["args"]["bonus_desc"]["args"]["bonus_n"]} {line["args"]["bonus_desc"]["args"]["bonus_type"]}'
                        if "2" in line["args"]["conservationBonuses"]["5"]:
                            bonus_2_str = f'{list(line["args"]["conservationBonuses"]["5"]["2"]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["5"]["2"]["bonus"].keys())[0]}'
                        elif "1" in line["args"]["conservationBonuses"]["5"]:
                            bonus_2_str = f'{list(line["args"]["conservationBonuses"]["5"]["1"]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["5"]["1"]["bonus"].keys())[0]}'
                        else:
                            bonus_2_str = f'{list(line["args"]["conservationBonuses"]["5"][1]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["5"][1]["bonus"].keys())[0]}'
                    else:
                        bonus_1_str = f'{list(line["args"]["conservationBonuses"]["5"][1]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["5"][1]["bonus"].keys())[0]}'
                        bonus_2_str = f'{list(line["args"]["conservationBonuses"]["5"][2]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["5"][2]["bonus"].keys())[0]}'
                    bonus_1_str = bonus_1_str.replace("Fac", "University")
                    bonus_2_str = bonus_2_str.replace("Fac", "University")
                    p1_info["5cp_bonus"] = [bonus_1_str, bonus_2_str]
                    p2_info["5cp_bonus"] = [bonus_1_str, bonus_2_str]
                if "8cp_bonus" not in p1_info:
                    bonus_1_str = f'{list(line["args"]["conservationBonuses"]["8"][1]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["8"][1]["bonus"].keys())[0]}'
                    bonus_2_str = f'{list(line["args"]["conservationBonuses"]["8"][2]["bonus"].values())[0]} {list(line["args"]["conservationBonuses"]["8"][2]["bonus"].keys())[0]}'
                    bonus_1_str = bonus_1_str.replace("Fac", "University")
                    bonus_2_str = bonus_2_str.replace("Fac", "University")
                    p1_info["8cp_bonus"] = [bonus_1_str, bonus_2_str]
                    p2_info["8cp_bonus"] = [bonus_1_str, bonus_2_str]
                if line["args"]["remove"].startswith("5"):
                    idx = int(line["args"]["remove"].split("-")[-1]) - 1
                    if line["args"]["player_id"] == p1_id:
                        p1_info["chosen_5cp_bonus"] = p1_info["5cp_bonus"][idx]
                    elif line["args"]["player_id"] == p2_id:
                        p2_info["chosen_5cp_bonus"] = p2_info["5cp_bonus"][idx]
                elif line["args"]["remove"].startswith("8"):
                    idx = int(line["args"]["remove"].split("-")[-1]) - 1
                    if line["args"]["player_id"] == p1_id:
                        p1_info["chosen_8cp_bonus"] = p1_info["8cp_bonus"][idx]
                    elif line["args"]["player_id"] == p2_id:
                        p2_info["chosen_8cp_bonus"] = p2_info["8cp_bonus"][idx]
            # Base cons
            elif line["type"] == "slideMeeples" and "card" in line["args"]:
                if line["args"]["card"]["location"] == "base_1":
                    p1_info["base_project_1"] = line["args"]["card_name"]
                    p2_info["base_project_1"] = line["args"]["card_name"]
                elif line["args"]["card"]["location"] == "base_2":
                    p1_info["base_project_2"] = line["args"]["card_name"]
                    p2_info["base_project_2"] = line["args"]["card_name"]
                elif line["args"]["card"]["location"] == "base_3":
                    p1_info["base_project_3"] = line["args"]["card_name"]
                    p2_info["base_project_3"] = line["args"]["card_name"]
            # Action cards draft
            elif line["type"] == "updateInitialActionCardSelection":
                if log["channel"].split("p")[-1] == str(p1_id) and not p1_info["first_draft"]:
                    p1_info["first_draft"] = line["args"]["args"]["_private"]["selection"]
                elif log["channel"].split("p")[-1] == str(p1_id) and not p1_info["second_draft"]:
                    p1_info["second_draft"] = line["args"]["args"]["_private"]["selection"]
                elif log["channel"].split("p")[-1] == str(p2_id) and not p2_info["first_draft"]:
                    p2_info["first_draft"] = line["args"]["args"]["_private"]["selection"]
                elif log["channel"].split("p")[-1] == str(p2_id) and not p2_info["second_draft"]:
                    p2_info["second_draft"] = line["args"]["args"]["_private"]["selection"]
            # End game scoring
            elif end_game_triggered and line["type"] == "getBonuses" and "card_name" in line["args"] and line["args"]["card_name"].title() in END_GAMES:
                if line["args"]["player_id"] == p1_id:
                    p1_info["endgame_scores"].append({
                        "endgame": line["args"]["card_name"],
                        "cp": line["args"]["bonuses"]["conservation"]
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["endgame_scores"].append({
                        "endgame": line["args"]["card_name"],
                        "cp": line["args"]["bonuses"]["conservation"]
                    })
            # Sponsors end game scoring
            elif end_game_triggered and line["type"] == "getBonuses" and (("card_name" in line["args"] and line["args"]["card_name"].title() not in END_GAMES) or ("source" in line["args"] and line["args"]["source"].title() not in END_GAMES)):
                if line["args"]["player_id"] == p1_id and "card_name" in line["args"] and line["args"]["card_name"] in [s["sponsor"] for s in p1_info["played_sponsors"]]:
                    p1_info["endgame_from_sponsors"].append({
                        "sponsor": line["args"]["card_name"],
                        "cp": line["args"]["bonuses"]["conservation"] if "conservation" in line["args"]["bonuses"] else 0,
                        "appeal": line["args"]["bonuses"]["appeal"] if "appeal" in line["args"]["bonuses"] else 0
                    })
                elif line["args"]["player_id"] == p1_id and "source" in line["args"] and line["args"]["source"] in [s["sponsor"] for s in p1_info["played_sponsors"]]:
                    p1_info["endgame_from_sponsors"].append({
                        "sponsor": line["args"]["source"],
                        "cp": line["args"]["bonuses"]["conservation"] if "conservation" in line["args"]["bonuses"] else 0,
                        "appeal": line["args"]["bonuses"]["appeal"] if "appeal" in line["args"]["bonuses"] else 0
                    })
                elif line["args"]["player_id"] == p2_id and "card_name" in line["args"] and line["args"]["card_name"] in [s["sponsor"] for s in p2_info["played_sponsors"]]:
                    p2_info["endgame_from_sponsors"].append({
                        "sponsor": line["args"]["card_name"],
                        "cp": line["args"]["bonuses"]["conservation"] if "conservation" in line["args"]["bonuses"] else 0,
                        "appeal": line["args"]["bonuses"]["appeal"] if "appeal" in line["args"]["bonuses"] else 0
                    })
                elif line["args"]["player_id"] == p2_id and "source" in line["args"] and line["args"]["source"] in [s["sponsor"] for s in p2_info["played_sponsors"]]:
                    p2_info["endgame_from_sponsors"].append({
                        "sponsor": line["args"]["source"],
                        "cp": line["args"]["bonuses"]["conservation"] if "conservation" in line["args"]["bonuses"] else 0,
                        "appeal": line["args"]["bonuses"]["appeal"] if "appeal" in line["args"]["bonuses"] else 0
                    })
            # End game discard
            elif line["type"] == "pDiscardCards" and "scoringCard" in line["args"] and line["args"]["scoringCard"]:
                if line["args"]["player_id"] == p1_id:
                    p1_info["discarded_endgame"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
                elif line["args"]["player_id"] == p2_id:
                    p2_info["discarded_endgame"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
            # Trigger end game
            elif line["type"] == "endOfGame":
                end_game_triggered = True
            # Track display cards
            elif line["type"] == "fillPool":
                for key, card in line["args"]["card_names"]["args"].items():
                    if key.startswith("card_name_") and card["args"]["card_name"] not in p1_info["display_cards"]:
                        p1_info["display_cards"].append(card["args"]["card_name"])
                        p2_info["display_cards"].append(card["args"]["card_name"])
            # Advance break
            elif line["type"] == "startBreak":
                round += 1

            # CP history
            if line["type"] == "getBonuses" and "conservation" in line["args"]["bonuses"]:
                if line["args"]["player_id"] == p1_id:
                    p1_cp += line["args"]["bonuses"]["conservation"]
                    p1_info["cp_history"].append({
                        "move": move,
                        "round": round,
                        "cp": p1_cp
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_cp += line["args"]["bonuses"]["conservation"]
                    p2_info["cp_history"].append({
                        "move": move,
                        "round": round,
                        "cp": p2_cp
                    })
            elif line["type"] == "donation":
                if line["args"]["player_id"] == p1_id:
                    p1_cp += 1
                    p1_info["cp_history"].append({
                        "move": move,
                        "round": round,
                        "cp": p1_cp
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_cp += 1
                    p2_info["cp_history"].append({
                        "move": move,
                        "round": round,
                        "cp": p2_cp
                    })
            # Appeal history
            if line["type"] == "getBonuses" and "appeal" in line["args"]["bonuses"]:
                if line["args"]["player_id"] == p1_id:
                    p1_appeal += line["args"]["bonuses"]["appeal"]
                    p1_info["appeal_history"].append({
                        "move": move,
                        "round": round,
                        "appeal": p1_appeal
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_appeal += line["args"]["bonuses"]["appeal"]
                    p2_info["appeal_history"].append({
                        "move": move,
                        "round": round,
                        "appeal": p2_appeal
                    })
            elif line["type"] == "releaseAnimal":
                if line["args"]["player_id"] == p1_id:
                    if "bonuses" in line["args"] and "appeal" in line["args"]["bonuses"]:
                        p1_appeal -= line["args"]["bonuses"]["appeal"]
                    else:
                        p1_appeal -= 0
                    p1_info["appeal_history"].append({
                        "move": move,
                        "round": round,
                        "appeal": p1_appeal
                    })
                elif line["args"]["player_id"] == p2_id:
                    if "bonuses" in line["args"] and "appeal" in line["args"]["bonuses"]:
                        p2_appeal -= line["args"]["bonuses"]["appeal"]
                    else:
                        p2_appeal -= 0
                    p2_info["appeal_history"].append({
                        "move": move,
                        "round": round,
                        "appeal": p2_appeal
                    })
            
            # Animals action history
            if line["type"] == "chooseActionCard" and line["args"]["action_card_type"] == "Animals":
                if line["args"]["player_id"] == p1_id:
                    p1_info["animals_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["animals_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
            # Sponsors action history
            elif line["type"] == "chooseActionCard" and line["args"]["action_card_type"] == "Sponsors":
                if line["args"]["player_id"] == p1_id:
                    p1_info["sponsors_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["sponsors_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
            # Association action history
            elif line["type"] == "chooseActionCard" and line["args"]["action_card_type"] == "Association":
                current_player_id = line["args"]["player_id"]
                partner_zoo = None
                university = None
                take_2_rep = False
                project = None
                for j in range(move, min(move + 20, len(logs))):
                    for tmp_idx, tmp_line in enumerate(logs[j]["data"]):
                        tmp_player_id = tmp_line["args"]["player_id"] if "player_id" in tmp_line["args"] else None
                        if tmp_player_id != current_player_id:
                            continue
                        if tmp_line["type"] == "slideMeeples" and "meeples" in tmp_line["args"] and tmp_line["args"]["meeples"] and tmp_line["args"]["meeples"][0]["location"].startswith("partner"):
                            partner_zoo = tmp_line["args"]["meeples"][0]["type"].split("-")[-1]
                        elif tmp_line["type"] == "slideMeeples" and "meeples" in tmp_line["args"] and tmp_line["args"]["meeples"] and tmp_line["args"]["meeples"][0]["location"].startswith("university"):
                            university = UNIVERSITY_MAP[tmp_line["args"]["meeples"][0]["type"]]
                        elif tmp_line["type"] == "slideMeeples" and "meeples" in tmp_line["args"] and tmp_line["args"]["meeples"] and tmp_line["args"]["meeples"][0]["location"].startswith("association_5") and "supports a conservation" in tmp_line["log"]:
                            project = tmp_line["args"]["card_name"]
                        elif tmp_line["type"] == "slideMeeples" and "meeples" in tmp_line["args"] and tmp_line["args"]["meeples"] and tmp_line["args"]["meeples"][0]["location"].startswith("association_2"):
                            take_2_rep = True
                if line["args"]["player_id"] == p1_id:
                    p1_info["association_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                        "partner_zoo": partner_zoo,
                        "university": university,
                        "take_2_rep": take_2_rep,
                        "project": project,
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["association_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                        "partner_zoo": partner_zoo,
                        "university": university,
                        "take_2_rep": take_2_rep,
                        "project": project,
                    })
            # Build action history
            elif line["type"] == "chooseActionCard" and line["args"]["action_card_type"] == "Build":
                if line["args"]["player_id"] == p1_id:
                    p1_info["build_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["build_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
            # Cards action history
            elif line["type"] == "chooseActionCard" and line["args"]["action_card_type"] == "Cards":
                if line["args"]["player_id"] == p1_id:
                    p1_info["cards_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["cards_action_history"].append({
                        "move": move,
                        "round": round,
                        "strength": line["args"]["strength"],
                        "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                        "upgraded": line["args"]["action_card_level"] == "II",
                    })

            # Cards drawn
            if line["type"] == "pDrawCards" and "card_names" in line["args"] and "scoringCard" not in line["args"]:
                if line["args"]["player_id"] == p1_id:
                    p1_info["cards_drawn"].extend([arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)])
                elif line["args"]["player_id"] == p2_id:
                    p2_info["cards_drawn"].extend([arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)])
            # Project rewards
            if doing_project and (line["type"] == "getBonuses" or line["type"] == "takeBonus" or line["type"] == "buyBuilding" or line["type"] == "snapCard" or line["type"] == "slideMeeples"):
                if line["type"] == "buyBuilding" and "building" in line["args"] and line["args"]["building"]["type"] == "size-2":
                    current_project_reward["reward"] = "2-size"
                if line["type"] == "cutDown":
                    current_project_reward["reward"] = "Cut Down"
                if map_info[table_id][current_project_reward["player_id"]].startswith("Map T1") and line["type"] == "snapCard" and line["log"].endswith("in reputation range from the display"):
                    current_project_reward["reward"] = "Draw from range"
                if "reward" not in current_project_reward and line["type"] == "getBonuses" and "source" in line["args"] and line["args"]["source"] == "map bonus space":
                    if "money" in line["args"]["bonuses"] and line["args"]["bonuses"]["money"] == 12:
                        current_project_reward["reward"] = "12 Money"
                    elif "money" in line["args"]["bonuses"] and line["args"]["bonuses"]["money"] == 5:
                        current_project_reward["reward"] = "5 Money"
                    elif "xtoken" in line["args"]["bonuses"] and line["args"]["bonuses"]["xtoken"] >= 1:
                        current_project_reward["reward"] = "3 X Token"
                    elif "conservation" in line["args"]["bonuses"] and line["args"]["bonuses"]["conservation"] == 1:
                        current_project_reward["reward"] = "1 CP"
                if "reward" not in current_project_reward and line["type"] == "snapCard":
                    if log["data"][idx + 1]["type"] == "gameStateChange" and "args" in log["data"][idx + 1]["args"] and log["data"][idx + 1]["args"]["args"] and "source" in log["data"][idx + 1]["args"]["args"] and log["data"][idx + 1]["args"]["args"]["source"] == "map bonus space":
                        pass
                    else:
                        current_project_reward["reward"] = "Snapping"
                if "reward" not in current_project_reward and line["type"] == "slideMeeples" and "gains a new Association worker" in line["log"]:
                    if idx > 0 and not (log["data"][idx-1]["type"] == "takeBonus" and log["data"][idx-1]["args"]["bonus_desc"]["args"]["bonus_type"] == "add-worker"):
                        current_project_reward["reward"] = "Worker"
                    elif idx == 0:
                        current_project_reward["reward"] = "Worker"
            # Played projects
            if line["type"] == "slideMeeples" and "supports a conservation project" in line["log"]:
                if line["args"]["player_id"] == p1_id:
                    p1_info["played_projects"].append({
                        "project": line["args"]["card_name"],
                        "round": round,
                        "order": len(p1_info["played_projects"]) + 1,
                        "from_hand": line["args"]["card"]["location"] == "hand",
                        "leeching": line["args"]["card"]["location"].startswith("projects_"),
                        "slot": line["args"]["slot"],
                        "move": move,
                    })
                elif line["args"]["player_id"] == p2_id:
                    p2_info["played_projects"].append({
                        "project": line["args"]["card_name"],
                        "round": round,
                        "order": len(p2_info["played_projects"]) + 1,
                        "from_hand": line["args"]["card"]["location"] == "hand",
                        "leeching": line["args"]["card"]["location"].startswith("projects_"),
                        "slot": line["args"]["slot"],
                        "move": move,
                    })
            
            if line["type"] == "slideMeeples" and "supports a conservation project" in line["log"]:
                doing_project = True
                current_project_reward["player_id"] = line["args"]["player_id"]
                current_project_reward["project"] = line["args"]["card_name"]
                if line["args"]["slot"] == "the third slot":
                    if current_project_reward["project"].upper() in BASE_CONS or \
                        current_project_reward["project"].upper() in BREEDING or \
                        current_project_reward["project"].upper() in MANAGEMENT or \
                        current_project_reward["project"].upper() in OTHER_PROJECTS:
                        current_project_reward["cp"] = 2
                    elif current_project_reward["project"].upper() in RELEASES:
                        current_project_reward["cp"] = 3
                elif line["args"]["slot"] == "the second slot":
                    if current_project_reward["project"].upper() in BASE_CONS_4CP or \
                        current_project_reward["project"].upper() in RELEASES:
                        current_project_reward["cp"] = 4
                    elif current_project_reward["project"].upper() in BASE_CONS_3CP or \
                        current_project_reward["project"].upper() in OTHER_PROJECTS:
                        current_project_reward["cp"] = 3
                    elif current_project_reward["project"].upper() in BREEDING:
                        current_project_reward["cp"] = 1
                    elif current_project_reward["project"].upper() in MANAGEMENT:
                        current_project_reward["cp"] = 2
                elif line["args"]["slot"] == "the first slot":
                    if current_project_reward["project"].upper() in BASE_CONS or \
                        current_project_reward["project"].upper() in RELEASES:
                        current_project_reward["cp"] = 5
                    elif current_project_reward["project"].upper() in BREEDING or \
                        current_project_reward["project"].upper() in MANAGEMENT:
                        current_project_reward["cp"] = 2
                    elif current_project_reward["project"].upper() in OTHER_PROJECTS:
                        current_project_reward["cp"] = 4
            if doing_project and line["type"] == "actionCardCleanup":
                current_project_reward["round"] = round
                if "reward" not in current_project_reward:
                    if (idx + 1) < len(log["data"]) and log["data"][idx + 1]["type"] == "midmessage" and "gets an extra action" in log["data"][idx + 1]["log"] and "source" in log["data"][idx + 1]["args"] and log["data"][idx + 1]["args"]["source"] == "map bonus space":
                        current_project_reward["reward"] = "Determination"
                    if (idx + 2) < len(log["data"]) and log["data"][idx + 2]["type"] == "midmessage" and "gets an extra action" in log["data"][idx + 2]["log"] and "source" in log["data"][idx + 1]["args"] and log["data"][idx + 2]["args"]["source"] == "map bonus space":
                        current_project_reward["reward"] = "Determination"
                    if (idx + 3) < len(log["data"]) and log["data"][idx + 3]["type"] == "midmessage" and "gets an extra action" in log["data"][idx + 3]["log"] and "source" in log["data"][idx + 1]["args"] and log["data"][idx + 3]["args"]["source"] == "map bonus space":
                        current_project_reward["reward"] = "Determination"
                    if (idx + 4) < len(log["data"]) and log["data"][idx + 4]["type"] == "midmessage" and "gets an extra action" in log["data"][idx + 4]["log"] and "source" in log["data"][idx + 1]["args"] and log["data"][idx + 4]["args"]["source"] == "map bonus space":
                        current_project_reward["reward"] = "Determination"
                if "reward" not in current_project_reward:
                    if map_info[table_id][current_project_reward["player_id"]].startswith("Map 6"):
                        current_project_reward["reward"] = "Clever"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 9"):
                        current_project_reward["reward"] = "Remove Continent Cube"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 11"):
                        current_project_reward["reward"] = "Upgrade"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 12"):
                        current_project_reward["reward"] = "Animal Magnet"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 13"):
                        current_project_reward["reward"] = "Adapt 3"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 14"):
                        current_project_reward["reward"] = "Play a person sponsor"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 7"):
                        current_project_reward["reward"] = "Pouching"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 10"):
                        current_project_reward["reward"] = "2 Reputation"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 4"):
                        current_project_reward["reward"] = "University"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 8"):
                        current_project_reward["reward"] = "Partner Zoo"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 5"):
                        current_project_reward["reward"] = "Aviary/Reptile House"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map 1"):
                        current_project_reward["reward"] = "Marketing"
                    elif map_info[table_id][current_project_reward["player_id"]].startswith("Map T1"):
                        current_project_reward["reward"] = "3 Reputation"
                if current_project_reward["player_id"] == p1_id:
                    if "reward" not in current_project_reward and len(p1_info["project_rewards"]) == 6:
                        taken_rewards = set(r["reward"] for r in p1_info["project_rewards"])
                        current_project_reward["reward"] = list(BASE_PROJECT_REWARDS - taken_rewards)[0]
                    del current_project_reward["player_id"]
                    current_project_reward["order"] = len(p1_info["project_rewards"]) + 1
                    p1_info["project_rewards"].append(current_project_reward)
                elif current_project_reward["player_id"] == p2_id:
                    if "reward" not in current_project_reward and len(p2_info["project_rewards"]) == 6:
                        taken_rewards = set(r["reward"] for r in p2_info["project_rewards"])
                        current_project_reward["reward"] = list(BASE_PROJECT_REWARDS - taken_rewards)[0]
                    del current_project_reward["player_id"]
                    current_project_reward["order"] = len(p2_info["project_rewards"]) + 1
                    p2_info["project_rewards"].append(current_project_reward)
                doing_project = False
                current_project_reward = {}
            
            prev_prev_line = prev_line
            prev_line = line

    if "chosen_5cp_bonus" not in p1_info:
        p1_info["chosen_5cp_bonus"] = "5 money"
    if "chosen_5cp_bonus" not in p2_info:
        p2_info["chosen_5cp_bonus"] = "5 money"
    if "chosen_8cp_bonus" not in p1_info:
        p1_info["chosen_8cp_bonus"] = "5 money"
    if "chosen_8cp_bonus" not in p2_info:
        p2_info["chosen_8cp_bonus"] = "5 money"

    if not(p1_info["endgame_scores"]):
        kept_endgame = set(p1_info["endgame"]) - set(p1_info["discarded_endgame"])
        p1_info["endgame_scores"] = [{"endgame": list(kept_endgame)[0], "cp": 0}]
    if not(p2_info["endgame_scores"]):
        kept_endgame = set(p2_info["endgame"]) - set(p2_info["discarded_endgame"])
        p2_info["endgame_scores"] = [{"endgame": list(kept_endgame)[0], "cp": 0}]
    return p1_info, p2_info
