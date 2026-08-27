import json

from const import *


def _format_location(x, y, rotation):
    return f'{x}:{y}:{rotation}'


def setupActionCards_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if line["args"]["player_id"] == p1_id:
        for action_card in line["args"]["action_cards"]:
            action = action_card["name"].lower()
            p1_info[f"{action.capitalize()}_Action_Card_Number"] = action_card["number"]
            p1_info[f"{action}_starting_strength"] = action_card["strength"]
            game_state["found_p1_starting_strength"] = True
    elif line["args"]["player_id"] == p2_id:
        for action_card in line["args"]["action_cards"]:
            action = action_card["name"].lower()
            p2_info[f"{action.capitalize()}_Action_Card_Number"] = action_card["number"]
            p2_info[f"{action}_starting_strength"] = action_card["strength"]
            game_state["found_p2_starting_strength"] = True
    for action_card in line["args"]["action_cards"]:
        action_card_id = action_card["id"]
        action_card_type = action_card["type"]
        game_state["action_cards_id_map"][action_card_id] = action_card_type


def gameStateChange_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if not game_state["found_p1_starting_strength"] and line["args"]["active_player"] == p1_id:
        for data_idx, action in enumerate(["build", "cards", "animals", "association", "sponsors"]):
            p1_info[f"{action.capitalize()}_Action_Card_Number"] = 0
            p1_info[f"{action}_starting_strength"] = line["args"]["args"]["strengths"][str(data_idx + 1)]
        game_state["found_p1_starting_strength"] = True
    elif not game_state["found_p2_starting_strength"] and line["args"]["active_player"] == p2_id:
        for data_idx, action in enumerate(["build", "cards", "animals", "association", "sponsors"]):
            p2_info[f"{action.capitalize()}_Action_Card_Number"] = 0
            p2_info[f"{action}_starting_strength"] = line["args"]["args"]["strengths"][str(data_idx + 6)]
        game_state["found_p2_starting_strength"] = True


def pDrawCards_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Endgame draw
    if line["log"].endswith("from the deck (scoring cards)"):
        if line["args"]["player_id"] == p1_id:
            p1_info["endgame"] = [line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"], line["args"]["card_names"]["args"]["card_name_1"]["args"]["card_name"]]
        elif line["args"]["player_id"] == p2_id:
            p2_info["endgame"] = [line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"], line["args"]["card_names"]["args"]["card_name_1"]["args"]["card_name"]]
    # Starting hand
    if "opening_cards" not in p1_info and line["args"]["player_id"] == p1_id:
        p1_info["opening_cards"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
        for card in p1_info["opening_cards"]:
            p1_info["cards_life_cycle"].append({
                "card": card,
                "acquired_round": 0,
                "acquired_move": move,
                "acquisition_method": "Starting Hand",
                "played_round": None,
                "played_move": None,
                "discarded_round": None,
                "discarded_move": None,
            })
    elif "opening_cards" not in p2_info and line["args"]["player_id"] == p2_id:
        p2_info["opening_cards"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
        for card in p2_info["opening_cards"]:
            p2_info["cards_life_cycle"].append({
                "card": card,
                "acquired_round": 0,
                "acquired_move": move,
                "acquisition_method": "Starting Hand",
                "played_round": None,
                "played_move": None,
                "discarded_round": None,
                "discarded_move": None,
            })
    # Cards life cycle v1
    if "card_names" in line["args"] and "scoringCard" not in line["args"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["cards_drawn"].extend([arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)])
        elif line["args"]["player_id"] == p2_id:
            p2_info["cards_drawn"].extend([arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)])
    # Cards life cycle v2
    if "card_names" in line["args"] and "scoringCard" not in line["args"]:
        if move > 11:
            if "scavenging effect" in line["log"]:
                acquisition_method = "Scavenging"
            elif "perception effect" in line["log"]:
                acquisition_method = "Perception"
            elif "hunter effect" in line["log"]:
                acquisition_method = "Hunter"
            elif "scuba dive effect" in line["log"]:
                acquisition_method = "Scuba Dive"
            elif "sprint effect" in line["log"]:
                acquisition_method = "Sprint"
            elif "Waza Special" in line["log"]:
                acquisition_method = "Waza Special"
            elif "Horse Whisperer" in line["log"]:
                acquisition_method = "Horse Whisperer"
            elif "monkey gang" in line["log"]:
                acquisition_method = "Monkey Gang"
            elif "gaining a new university" in line["log"]:
                acquisition_method = "Animal University"
            elif "Map 8 effect" in line["log"]:
                acquisition_method = "HH draw"
            elif "Assertion" in line["log"]:
                acquisition_method = "Assertion"
            elif "Pilfering effect" in line["log"]:
                acquisition_method = "Pifler"
            elif "Dominance" in line["log"]:
                acquisition_method = "Dominance"
            elif """with <${type}> (${source})""" in line["log"]:
                if "source" in line["args"] and line["args"]["source"] in ["Map 14 effect", "1st worker bonus", "2nd worker bonus", "last worker bonus"]:
                    acquisition_method = "Lagoon"
                else:
                    acquisition_method = "Management Plan"
            else: # Do we need to distinguish between scilab/card draw on floor/cards action
                acquisition_method = "Manual Draw"
            if line["args"]["player_id"] == p1_id:
                for args in line["args"]["card_names"]["args"].values():
                    if isinstance(args, dict):
                        p1_info["cards_life_cycle"].append({
                            "card": args["args"]["card_name"],
                            "acquired_round": game_state["round"],
                            "acquired_move": move,
                            "acquisition_method": acquisition_method,
                            "played_round": None,
                            "played_move": None,
                            "discarded_round": None,
                            "discarded_move": None,
                        })
            elif line["args"]["player_id"] == p2_id:
                for args in line["args"]["card_names"]["args"].values():
                    if isinstance(args, dict):
                        p2_info["cards_life_cycle"].append({
                            "card": args["args"]["card_name"],
                            "acquired_round": game_state["round"],
                            "acquired_move": move,
                            "acquisition_method": acquisition_method,
                            "played_round": None,
                            "played_move": None,
                            "discarded_round": None,
                            "discarded_move": None,
                        })
    # Lagoon opening draw
    if "source" in line["args"] and line["args"]["source"] == "Map 14 effect":
        if "opening_cards" in p1_info and len(p1_info["opening_cards"]) == 8:
            p1_info["opening_cards"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
            p1_info["cards_life_cycle"].append({
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "acquired_round": 0,
                "acquired_move": move,
                "acquisition_method": "Lagoon",
                "played_round": None,
                "played_move": None,
                "discarded_round": None,
                "discarded_move": None,
            })
        elif "opening_cards" in p2_info and len(p2_info["opening_cards"]) == 8:
            p2_info["opening_cards"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
            p2_info["cards_life_cycle"].append({
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "acquired_round": 0,
                "acquired_move": move,
                "acquisition_method": "Lagoon",
                "played_round": None,
                "played_move": None,
                "discarded_round": None,
                "discarded_move": None,
            })
    # Adapt history
    if "adapt effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["adapt_history"].append({
                "round": game_state["round"],
                "move": move,
                "draw": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                "discard": []
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["adapt_history"].append({
                "round": game_state["round"],
                "move": move,
                "draw": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                "discard": []
            })
    # Pilfer card
    if "Pilfering effect" in line["log"]:
        if game_state["in_pilfer"] and game_state["in_double_pilfer"]:
            game_state["in_double_pilfer"] = False
        elif game_state["in_pilfer"]:
            game_state["in_pilfer"] = False
        if line["args"]["player_id"] == p1_id:
            p1_info["pilfer_history"][-1]["cards"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
        elif line["args"]["player_id"] == p2_id:
            p2_info["pilfer_history"][-1]["cards"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
    # Drawing board hunt
    if "hunter effect" in line["log"] and len(line["args"]["cards"]) == 4:
        if not game_state["in_animals_action"] or (game_state["in_animals_action"] and all(a.upper() not in HUNT_ANIMALS for a in game_state["current_played_animals"])):
            if line["args"]["player_id"] == p1_id:
                p1_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "hunt"
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "hunt"
                })


def pDiscardCards_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Starting keep and discard
    if "opening_discard" not in p1_info and line["args"]["player_id"] == p1_id:
        p1_info["opening_discard"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
        p1_info["opening_keep"] = list(set(p1_info["opening_cards"]) - set(p1_info["opening_discard"]))
        for discard in p1_info["opening_discard"]:
            for card in p1_info["cards_life_cycle"]:
                if card["card"] == discard:
                    card["discarded_round"] = 0
                    card["discarded_move"] = move
    elif "opening_discard" not in p2_info and line["args"]["player_id"] == p2_id:
        p2_info["opening_discard"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
        p2_info["opening_keep"] = list(set(p2_info["opening_cards"]) - set(p2_info["opening_discard"]))
        for discard in p2_info["opening_discard"]:
            for card in p2_info["cards_life_cycle"]:
                if card["card"] == discard:
                    card["discarded_round"] = 0
                    card["discarded_move"] = move
    # Endgame discard
    if "scoring card" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["discarded_endgame"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
        elif line["args"]["player_id"] == p2_id:
            p2_info["discarded_endgame"].append(line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"])
    # Scuba dive history
    if "scuba dive effect" in line["log"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["scuba_dive_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["scuba_dive_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
    elif "no sponsor" in line["log"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["scuba_dive_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": None,
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["scuba_dive_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": None,
                })
    # Hunt history
    if "hunter effect" in line["log"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["hunt_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["hunt_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
        elif isinstance(line["args"]["card_names"]["args"], list):
            if line["args"]["player_id"] == p1_id:
                p1_info["hunt_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [],
                    "keep": line["args"]["card_name"],
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["hunt_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [],
                    "keep": line["args"]["card_name"],
                })
    elif "no animal" in line["log"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["hunt_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": None,
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["hunt_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": None,
                })
    # Perception history
    if "cards2" in line["args"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["perception_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": [arg["args"]["card_name"] for arg in line["args"]["card_names2"]["args"].values() if isinstance(arg, dict)],
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["perception_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": [arg["args"]["card_name"] for arg in line["args"]["card_names2"]["args"].values() if isinstance(arg, dict)],
                })
    # Scavenging history
    if "cards" in line["args"] and "card_name" in line["args"] and "scoringCard" not in line["args"] and "hunter effect" not in line["log"] and "scuba dive effect" not in line["log"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["scavenging_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["scavenging_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
    # Resistance history
    if "cards" in line["args"] and "card_name" in line["args"] and "scoringCard" in line["args"]:
        if isinstance(line["args"]["card_names"]["args"], dict):
            if line["args"]["player_id"] == p1_id:
                p1_info["resistance_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["resistance_history"].append({
                    "round": game_state["round"],
                    "move": move,
                    "discard": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
                    "keep": line["args"]["card_name"],
                })
    # Adapt history
    if "adapt effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["adapt_history"][-1]["discard"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
        elif line["args"]["player_id"] == p2_id:
            p2_info["adapt_history"][-1]["discard"] = [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)]
    # Pouch history
    if "You pouch" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["pouch_history"].append({
                "round": game_state["round"],
                "move": move,
                "cards": [x["args"]["card_name"] for x in line["args"]["card_names"]["args"].values() if isinstance(x, dict)],
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["pouch_history"].append({
                "round": game_state["round"],
                "move": move,
                "cards": [x["args"]["card_name"] for x in line["args"]["card_names"]["args"].values() if isinstance(x, dict)],
            })
    # Sunbathing history
    if "You sell" in line["log"] and "money" in line["args"]["bonuses"] and line["args"]["bonuses"]["money"] > 0:
        if line["args"]["player_id"] == p1_id:
            p1_info["sunbathing_history"].append({
                "round": game_state["round"],
                "move": move,
                "cards": [x["args"]["card_name"] for x in line["args"]["card_names"]["args"].values() if isinstance(x, dict)],
                "money": line["args"]["bonuses"]["money"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["sunbathing_history"].append({
                "round": game_state["round"],
                "move": move,
                "cards": [x["args"]["card_name"] for x in line["args"]["card_names"]["args"].values() if isinstance(x, dict)],
                "money": line["args"]["bonuses"]["money"]
            })
    # Glide history
    if "Glide effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["glide_history"].append({
                "round": game_state["round"],
                "move": move,
                "glided": [x["args"]["card_name"] for x in line["args"]["card_names"]["args"].values() if isinstance(x, dict)],
                "effects": [],
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["glide_history"].append({
                "round": game_state["round"],
                "move": move,
                "glided": [x["args"]["card_name"] for x in line["args"]["card_names"]["args"].values() if isinstance(x, dict)],
                "effects": [],
            })
    # Sunbathing sponsors history
    if "Sponsors3 effect" in line["log"]:
        if "to gain money" in line["log"]:
            effect = "money"
        elif "to increase Sponsors" in line["log"]:
            effect = "strength"
        if line["args"]["player_id"] == p1_id:
            p1_info["sunbathing_sponsors_history"].append({
                "move": move,
                "round": game_state["round"],
                "effect": effect,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["sunbathing_sponsors_history"].append({
                "move": move,
                "round": game_state["round"],
                "effect": effect,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
            })
    # Cards life cycle v2
    if "card_names" in line["args"] and "scoringCard" not in line["args"]:
        if move > 11:
            if isinstance(line["args"]["card_names"]["args"], dict):
                for args in line["args"]["card_names"]["args"].values():
                    if isinstance(args, dict):
                        if line["args"]["player_id"] == p1_id:
                            for card in p1_info["cards_life_cycle"]:
                                if card["card"] == args["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                                    card["discarded_round"] = game_state["round"]
                                    card["discarded_move"] = move
                                    break
                        elif line["args"]["player_id"] == p2_id:
                            for card in p2_info["cards_life_cycle"]:
                                if card["card"] == args["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                                    card["discarded_round"] = game_state["round"]
                                    card["discarded_move"] = move
                                    break
    # Snap sponsor discard
    if "to snap a Sponsor card (Sponsors4 effect)" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["snap_sponsors_history"].append({
                "round": game_state["round"],
                "move": move,
                "discard": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["snap_sponsors_history"].append({
                "round": game_state["round"],
                "move": move,
                "discard": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
            })


def upgradeCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Card upgrades
    if line["args"]["player_id"] == p1_id:
        if not p1_info["first_upgrade"]:
            p1_info["first_upgrade"] = line["args"]["action_card_type"]
        elif not p1_info["second_upgrade"]:
            p1_info["second_upgrade"] = line["args"]["action_card_type"]
        elif not p1_info["third_upgrade"]:
            p1_info["third_upgrade"] = line["args"]["action_card_type"]
        elif not p1_info["fourth_upgrade"]:
            p1_info["fourth_upgrade"] = line["args"]["action_card_type"]
        elif not p1_info["fifth_upgrade"]:
            p1_info["fifth_upgrade"] = line["args"]["action_card_type"]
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


def releaseAnimal_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Check round 1 release + Release Animals
    if game_state["round"] == 1:
        if line["args"]["player_id"] == p1_id:
            p1_info["has_round_1_release"] = True
            p1_info["round_1_release"] = line["args"]["card_name"]
        elif line["args"]["player_id"] == p2_id:
            p2_info["has_round_1_release"] = True
            p2_info["round_1_release"] = line["args"]["card_name"]
    if line["args"]["player_id"] == p1_id:
        p1_info["released_animals"].append({
            "animal": line["args"]["card_name"],
            "move": move,
            "round": game_state["round"],
            "from_enclosure": line["args"]["buildings"][0]["type"]
        })
        if "bonuses" in line["args"] and "appeal" in line["args"]["bonuses"]:
            game_state["p1_appeal"] -= line["args"]["bonuses"]["appeal"]
            p1_info["appeal_history"].append({
                "move": move,
                "round": game_state["round"],
                "appeal": game_state["p1_appeal"]
            })
    elif line["args"]["player_id"] == p2_id:
        p2_info["released_animals"].append({
            "animal": line["args"]["card_name"],
            "move": move,
            "round": game_state["round"],
            "from_enclosure": line["args"]["buildings"][0]["type"]
        })
        if "bonuses" in line["args"] and "appeal" in line["args"]["bonuses"]:
            game_state["p2_appeal"] -= line["args"]["bonuses"]["appeal"]
            p2_info["appeal_history"].append({
                "move": move,
                "round": game_state["round"],
                "appeal": game_state["p2_appeal"]
            })


def buyAnimal_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Track played animals
    if line["args"]["card"]["location"] != "rescueStation":
        game_state["current_played_animals"].append(line["args"]["card_name"])
        if line["args"]["player_id"] == p1_id:
            p1_info["played_animals"].append({
                "animal": line["args"]["card_name"],
                "round": game_state["round"],
                "cost": line["args"]["amount_money"],
                "from_display": line["args"]["fromDisplay"],
                "order": len(p1_info["played_animals"]) + 1,
                "move": move,
            })
            for card in p1_info["cards_life_cycle"]:
                if card["card"] == line["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                    card["played_round"] = game_state["round"]
                    card["played_move"] = move
                    break
        elif line["args"]["player_id"] == p2_id:
            p2_info["played_animals"].append({
                "animal": line["args"]["card_name"],
                "round": game_state["round"],
                "cost": line["args"]["amount_money"],
                "from_display": line["args"]["fromDisplay"],
                "order": len(p2_info["played_animals"]) + 1,
                "move": move,
            })
            for card in p2_info["cards_life_cycle"]:
                if card["card"] == line["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                    card["played_round"] = game_state["round"]
                    card["played_move"] = move
                    break
    # Tuck history
    if "in the rescue station" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["tuck_history"].append({
                "round": game_state["round"],
                "move": move,
                "from_hand": not line["args"]["fromDisplay"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["tuck_history"].append({
                "round": game_state["round"],
                "move": move,
                "from_hand": not line["args"]["fromDisplay"]
            })


def playSponsor_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, map_info, table_id):
    # Track played sponsors
    if line["args"]["player_id"] == p1_id:
        if line["args"]["card_name"] == "Waza Small Animal Program":
            game_state["p1_played_waza_small"] = True
        p1_info["played_sponsors"].append({
            "sponsor": line["args"]["card_name"],
            "round": game_state["round"],
            "order": len(p1_info["played_sponsors"]) + 1,
            "from_display": line["args"]["fromDisplay"],
            "move": move,
        })
        for card in p1_info["cards_life_cycle"]:
            if card["card"] == line["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                card["played_round"] = game_state["round"]
                card["played_move"] = move
                break
    elif line["args"]["player_id"] == p2_id:
        if line["args"]["card_name"] == "Waza Small Animal Program":
            game_state["p2_played_waza_small"] = True
        p2_info["played_sponsors"].append({
            "sponsor": line["args"]["card_name"],
            "round": game_state["round"],
            "order": len(p2_info["played_sponsors"]) + 1,
            "from_display": line["args"]["fromDisplay"],
            "move": move,
        })
        for card in p2_info["cards_life_cycle"]:
            if card["card"] == line["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                card["played_round"] = game_state["round"]
                card["played_move"] = move
                break
    # Lagoon person sponsor history
    if game_state["doing_project"] or game_state["in_break_income"]:
        if line["args"]["player_id"] == p1_id and map_info[table_id][p1_id].startswith("Map 14") and line["args"]["card_name"].upper() in PERSON_SPONSORS:
            p1_info["lagoon_person_sponsor_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_name"]
            })
        if line["args"]["player_id"] == p2_id and map_info[table_id][p2_id].startswith("Map 14") and line["args"]["card_name"].upper() in PERSON_SPONSORS:
            p2_info["lagoon_person_sponsor_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_name"]
            })


def buyBuilding_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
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
    # Manual build
    if game_state["in_build_action"]:
        building_type = line["args"]["building"]["type"]
        if building_type in STANDARD_ENCLOSURES or building_type in SPECIAL_ENCLOSURES or building_type in OTHER_BUILDINGS:
            if line["args"]["player_id"] == p1_id:
                p1_info["build_action_history"][-1][BUILDING_TYPE_KEY_MAP[building_type]].append({
                    "cost": line["args"]["amount_money"],
                    "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["build_action_history"][-1][BUILDING_TYPE_KEY_MAP[building_type]].append({
                    "cost": line["args"]["amount_money"],
                    "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
                })
    # Sponsor building
    if "for free" in line["log"] and line["args"]["building"]["type"] not in NON_SPECIAL_BUILDINGS:
        if line["args"]["player_id"] == p1_id:
            p1_info["sponsor_building"].append({
                "sponsor": line["args"]["building"]["type"],
                "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["sponsor_building"].append({
                "sponsor": line["args"]["building"]["type"],
                "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
            })
    # Park bonus
    if "for free" in line["log"] and line["args"]["building"]["type"] in ["large-bird-aviary", "reptile-house", "large-aquarium"] and game_state["doing_project"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["park_bonus"] = {
                "move": move,
                "round": game_state["round"],
                "type": line["args"]["building"]["type"],
                "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
            }
        elif line["args"]["player_id"] == p2_id:
            p2_info["park_bonus"] = {
                "move": move,
                "round": game_state["round"],
                "type": line["args"]["building"]["type"],
                "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
            }
    # All building locations
    if line["args"]["player_id"] == p1_id:
        p1_info["building_history"].append({
            "round": game_state["round"],
            "move": move,
            "type": line["args"]["building"]["type"],
            "id": line["args"]["building"]["id"],
            "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
        })
    elif line["args"]["player_id"] == p2_id:
        p2_info["building_history"].append({
            "round": game_state["round"],
            "move": move,
            "type": line["args"]["building"]["type"],
            "id": line["args"]["building"]["id"],
            "location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"])
        })


def slideMeeples_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, prev_line):
    # 2 cp worker check
    if line["log"] == "${player_name} gains a new Association worker" and prev_line["type"] == "takeBonus" and "source" not in prev_line["args"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["2cp_worker"] = True
        elif line["args"]["player_id"] == p2_id:
            p2_info["2cp_worker"] = True
    # Base cons
    if "card" in line["args"]:
        if line["args"]["card"]["location"] == "base_1":
            p1_info["base_project_1"] = line["args"]["card_name"]
            p2_info["base_project_1"] = line["args"]["card_name"]
        elif line["args"]["card"]["location"] == "base_2":
            p1_info["base_project_2"] = line["args"]["card_name"]
            p2_info["base_project_2"] = line["args"]["card_name"]
        elif line["args"]["card"]["location"] == "base_3":
            p1_info["base_project_3"] = line["args"]["card_name"]
            p2_info["base_project_3"] = line["args"]["card_name"]
    # New worker
    if "gains a new Association worker" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["worker_history"].append({
                "round": game_state["round"],
                "move": move,
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["worker_history"].append({
                "round": game_state["round"],
                "move": move,
            })
    # Partner zoo
    if "takes a new Partner zoo" in prev_line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["association_action_history"][-1]["partner_zoo"] = line["args"]["meeples"][0]["type"].split("-")[-1]
        elif line["args"]["player_id"] == p2_id:
            p2_info["association_action_history"][-1]["partner_zoo"] = line["args"]["meeples"][0]["type"].split("-")[-1]
    # University
    if "takes a new university" in prev_line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["association_action_history"][-1]["university"] = UNIVERSITY_MAP[line["args"]["meeples"][0]["type"]]
        elif line["args"]["player_id"] == p2_id:
            p2_info["association_action_history"][-1]["university"] = UNIVERSITY_MAP[line["args"]["meeples"][0]["type"]]
    # Project
    if "supports a conservation project" in line["log"]:
        game_state["doing_project"] = True
        game_state["current_project_reward"]["player_id"] = line["args"]["player_id"]
        game_state["current_project_reward"]["project"] = line["args"]["card_name"]
        if line["args"]["slot"] == "the third slot":
            if game_state["current_project_reward"]["project"].upper() in BASE_CONS or \
                game_state["current_project_reward"]["project"].upper() in BREEDING or \
                game_state["current_project_reward"]["project"].upper() in MANAGEMENT or \
                game_state["current_project_reward"]["project"].upper() in OTHER_PROJECTS:
                game_state["current_project_reward"]["cp"] = 2
            elif game_state["current_project_reward"]["project"].upper() in RELEASES:
                game_state["current_project_reward"]["cp"] = 3
        elif line["args"]["slot"] == "the second slot":
            if game_state["current_project_reward"]["project"].upper() in BASE_CONS_4CP or \
                game_state["current_project_reward"]["project"].upper() in RELEASES:
                game_state["current_project_reward"]["cp"] = 4
            elif game_state["current_project_reward"]["project"].upper() in BASE_CONS_3CP or \
                game_state["current_project_reward"]["project"].upper() in OTHER_PROJECTS:
                game_state["current_project_reward"]["cp"] = 3
            elif game_state["current_project_reward"]["project"].upper() in BREEDING:
                game_state["current_project_reward"]["cp"] = 1
            elif game_state["current_project_reward"]["project"].upper() in MANAGEMENT:
                game_state["current_project_reward"]["cp"] = 2
        elif line["args"]["slot"] == "the first slot":
            if game_state["current_project_reward"]["project"].upper() in BASE_CONS or \
                game_state["current_project_reward"]["project"].upper() in RELEASES:
                game_state["current_project_reward"]["cp"] = 5
            elif game_state["current_project_reward"]["project"].upper() in BREEDING or \
                game_state["current_project_reward"]["project"].upper() in MANAGEMENT:
                game_state["current_project_reward"]["cp"] = 2
            elif game_state["current_project_reward"]["project"].upper() in OTHER_PROJECTS:
                game_state["current_project_reward"]["cp"] = 4
        if line["args"]["player_id"] == p1_id:
            p1_info["association_action_history"][-1]["project"] = line["args"]["card_name"]
        elif line["args"]["player_id"] == p2_id:
            p2_info["association_action_history"][-1]["project"] = line["args"]["card_name"]
    # 2 Rep
    if "increases reputation" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["association_action_history"][-1]["2_rep"] = True
        elif line["args"]["player_id"] == p2_id:
            p2_info["association_action_history"][-1]["2_rep"] = True
    # Worker hire
    if "hires a new worker (Association2 effect)" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["worker_hire"].append({
                "round": game_state["round"],
                "move": move
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["worker_hire"].append({
                "round": game_state["round"],
                "move": move
            })
    # Played projects
    if "supports a conservation project" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["played_projects"].append({
                "project": line["args"]["card_name"],
                "round": game_state["round"],
                "order": len(p1_info["played_projects"]) + 1,
                "from_hand": line["args"]["card"]["location"] == "hand",
                "leeching": line["args"]["card"]["location"].startswith("projects_"),
                "slot": line["args"]["slot"],
                "move": move,
            })
            for card in p1_info["cards_life_cycle"]:
                if card["card"] == line["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                    card["played_round"] = round
                    card["played_move"] = move
                    break
        elif line["args"]["player_id"] == p2_id:
            p2_info["played_projects"].append({
                "project": line["args"]["card_name"],
                "round": game_state["round"],
                "order": len(p2_info["played_projects"]) + 1,
                "from_hand": line["args"]["card"]["location"] == "hand",
                "leeching": line["args"]["card"]["location"].startswith("projects_"),
                "slot": line["args"]["slot"],
                "move": move,
            })
            for card in p2_info["cards_life_cycle"]:
                if card["card"] == line["args"]["card_name"] and not card["played_round"] and not card["discarded_round"]:
                    card["played_round"] = round
                    card["played_move"] = move
                    break


def advanceBreak_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    _action = "Could not find action that caused break"
    # Break history
    if game_state["in_animals_action"]:
        _action = "animals"
    elif game_state["in_cards_action"]:
        _action = "cards"
    elif game_state["in_sponsors_action"]:
        _action = "sponsors"
    elif game_state["in_asso_action"]:
        _action = "asso"
    elif game_state["in_build_action"]:
        _action = "build"
    if line["args"]["player_id"] == p1_id:
        p1_info["break_history"].append({
            "round": game_state["round"],
            "move": move,
            "action": _action,
            "n": line["args"]["n"],
            "break": line["args"]["break"],
            "triggered_break": line["args"]["break"] == line["args"]["maxBreak"]
        })
    elif line["args"]["player_id"] == p2_id:
        p2_info["break_history"].append({
            "round": game_state["round"],
            "move": move,
            "action": _action,
            "n": line["args"]["n"],
            "break": line["args"]["break"],
            "triggered_break": line["args"]["break"] == line["args"]["maxBreak"]
        })


def takeBonus_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # 5cp and 8cp bonus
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
        data_idx = int(line["args"]["remove"].split("-")[-1]) - 1
        if line["args"]["player_id"] == p1_id:
            p1_info["chosen_5cp_bonus"] = p1_info["5cp_bonus"][data_idx]
        elif line["args"]["player_id"] == p2_id:
            p2_info["chosen_5cp_bonus"] = p2_info["5cp_bonus"][data_idx]
    elif line["args"]["remove"].startswith("8"):
        data_idx = int(line["args"]["remove"].split("-")[-1]) - 1
        if line["args"]["player_id"] == p1_id:
            p1_info["chosen_8cp_bonus"] = p1_info["8cp_bonus"][data_idx]
        elif line["args"]["player_id"] == p2_id:
            p2_info["chosen_8cp_bonus"] = p2_info["8cp_bonus"][data_idx]
    # 16 rep bonus
    if "source" in line["args"] and line["args"]["source"] == "maxing out reputation":
        bonus = line["args"]["bonus_desc"]["args"]["bonus_raw_desc"]
        if line["args"]["player_id"] == p1_id:
            p1_info["16rep_history"].append({
                "round": game_state["round"],
                "move": move,
                "bonus": bonus
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["16rep_history"].append({
                "round": game_state["round"],
                "move": move,
                "bonus": bonus
            })
    # Geo cube history
    if "source" in line["args"] and line["args"]["source"] == "Map 9 effect":
        if line["args"]["player_id"] == p1_id:
            p1_info["geo_cube_history"].append({
                "round": game_state["round"],
                "move": move,
                "bonus": line["args"]["bonus_desc"]["args"]["bonus_type"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["geo_cube_history"].append({
                "round": game_state["round"],
                "move": move,
                "bonus": line["args"]["bonus_desc"]["args"]["bonus_type"]
            })
    # Snap handsize token
    if line["args"]["bonus_desc"]["args"]["bonus_type"] == "bonus-increased-hand":
        game_state["snapping_handsize_token"] = True


def updateInitialActionCardSelection_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log):
    # Action cards draft
    if log["channel"].split("p")[-1] == str(p1_id) and not p1_info["first_draft"]:
        p1_info["first_draft"] = line["args"]["args"]["_private"]["selection"]
    elif log["channel"].split("p")[-1] == str(p1_id) and not p1_info["second_draft"]:
        p1_info["second_draft"] = line["args"]["args"]["_private"]["selection"]
    elif log["channel"].split("p")[-1] == str(p2_id) and not p2_info["first_draft"]:
        p2_info["first_draft"] = line["args"]["args"]["_private"]["selection"]
    elif log["channel"].split("p")[-1] == str(p2_id) and not p2_info["second_draft"]:
        p2_info["second_draft"] = line["args"]["args"]["_private"]["selection"]

    # Action cards draft v2
    choices = [f"{card['actionType']}{card['number']}" for card in line["args"]["args"]["_private"]["cards"]]
    if log["channel"].split("p")[-1] == str(p1_id):
        if len(p1_info["action_cards_draft"]) and choices == p1_info["action_cards_draft"][-1]["choices"]:
            pass
        else:
            p1_info["action_cards_draft"].append({
                "choices": choices,
                "cycle": len(p1_info["action_cards_draft"]) + 1
            })
    elif log["channel"].split("p")[-1] == str(p2_id):
        if len(p2_info["action_cards_draft"]) and choices == p2_info["action_cards_draft"][-1]["choices"]:
            pass
        else:
            p2_info["action_cards_draft"].append({
                "choices": choices,
                "cycle": len(p2_info["action_cards_draft"]) + 1
            })


def getBonuses_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # CP gain
    if "conservation" in line["args"]["bonuses"]:
        if line["args"]["player_id"] == p1_id:
            game_state["p1_cp"] += line["args"]["bonuses"]["conservation"]
            p1_info["cp_history"].append({
                "move": move,
                "round": game_state["round"],
                "cp": game_state["p1_cp"]
            })
        elif line["args"]["player_id"] == p2_id:
            game_state["p2_cp"] += line["args"]["bonuses"]["conservation"]
            p2_info["cp_history"].append({
                "move": move,
                "round": game_state["round"],
                "cp": game_state["p2_cp"]
            })
    # Appeal gain
    if "appeal" in line["args"]["bonuses"]:
        if line["args"]["player_id"] == p1_id:
            game_state["p1_appeal"] += line["args"]["bonuses"]["appeal"]
            p1_info["appeal_history"].append({
                "move": move,
                "round": game_state["round"],
                "appeal": game_state["p1_appeal"]
            })
        elif line["args"]["player_id"] == p2_id:
            game_state["p2_appeal"] += line["args"]["bonuses"]["appeal"]
            p2_info["appeal_history"].append({
                "move": move,
                "round": game_state["round"],
                "appeal": game_state["p2_appeal"]
            })
    # Rep gain
    if "reputation" in line["args"]["bonuses"]:
        if line["args"]["player_id"] == p1_id:
            game_state["p1_rep"] += line["args"]["bonuses"]["reputation"]
            p1_info["rep_history"].append({
                "move": move,
                "round": game_state["round"],
                "rep": game_state["p1_rep"]
            })
        elif line["args"]["player_id"] == p2_id:
            game_state["p2_rep"] += line["args"]["bonuses"]["reputation"]
            p2_info["rep_history"].append({
                "move": move,
                "round": game_state["round"],
                "rep": game_state["p2_rep"]
            })
    # Xtoken gain
    if "xtoken" in line["args"]["bonuses"]:
        if line["args"]["player_id"] == p1_id:
            game_state["p1_xtoken"] += line["args"]["bonuses"]["xtoken"]
            p1_info["xtoken_history"].append({
                "move": move,
                "round": game_state["round"],
                "xtoken": game_state["p1_xtoken"]
            })
        elif line["args"]["player_id"] == p2_id:
            game_state["p2_xtoken"] += line["args"]["bonuses"]["xtoken"]
            p2_info["xtoken_history"].append({
                "move": move,
                "round": game_state["round"],
                "xtoken": game_state["p2_xtoken"]
            })
    # Max rep bonus
    if "source" in line["args"] and line["args"]["source"] == "maxing out reputation":
        bonus = f"{list(line['args']['bonuses'].values())[0]} {list(line['args']['bonuses'].keys())[0]}"
        if line["args"]["player_id"] == p1_id:
            p1_info["16rep_history"].append({
                "round": game_state["round"],
                "move": move,
                "bonus": bonus
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["16rep_history"].append({
            "round": game_state["round"],
                "move": move,
                "bonus": bonus
            })
    # Glide bonus
    if "source" in line["args"] and line["args"]["source"] == "Glide effect":
        if "reputation" in line["args"]["bonuses"]:
            _effect = "reputation"
        elif "appeal" in line["args"]["bonuses"]:
            _effect = "appeal"
        if line["args"]["player_id"] == p1_id:
            p1_info["glide_history"][-1]["effects"].append(_effect)
        if line["args"]["player_id"] == p2_id:
            p2_info["glide_history"][-1]["effects"].append(_effect)
    # Pack history
    if "source" in line["args"] and line["args"]["source"] == "Pack action":
        if line["args"]["player_id"] == p1_id:
            p1_info["pack_history"].append({
                "round": game_state["round"],
                "move": move,
                "appeal": line["args"]["bonuses"]["appeal"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["pack_history"].append({
                "round": game_state["round"],
                "move": move,
                "appeal": line["args"]["bonuses"]["appeal"]
            })
    # Drawing board bonus
    if "source" in line["args"] and line["args"]["source"] == "Map 13 quarter bonus":
        if line["args"]["player_id"] == p1_id:
            if "reputation" in line["args"]["bonuses"]:
                p1_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "rep"
                })
            elif "appeal" in line["args"]["bonuses"]:
                p1_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "appeal"
                })
            elif "money" in line["args"]["bonuses"]:
                p1_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "money"
                })
        elif line["args"]["player_id"] == p2_id:
            if "reputation" in line["args"]["bonuses"]:
                p2_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "rep"
                })
            elif "appeal" in line["args"]["bonuses"]:
                p2_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "appeal"
                })
            elif "money" in line["args"]["bonuses"]:
                p2_info["quadrant_trigger"].append({
                    "round": game_state["round"],
                    "move": move,
                    "quadrant": "money"
                })
    # Obs appeal history
    if "source" in line["args"] and line["args"]["source"] == "Map 1 bonus":
        if line["args"]["player_id"] == p1_id:
            p1_info["obs_appeal_history"].append({
                "round": game_state["round"],
                "move": move,
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["obs_appeal_history"].append({
                "round": game_state["round"],
                "move": move,
            })
    # Sponsor value history
    if "card_name" in line["args"] or "source" in line["args"]:
        if "card_name" in line["args"] and line["args"]["card_name"].upper() in SPONSORS:
            if line["args"]["player_id"] == p1_id:
                p1_info["sponsor_value_history"].append({
                    "move": move,
                    "round": game_state["round"],
                    "source": line["args"]["card_name"],
                    "money": line["args"]["bonuses"].get("money", None),
                    "appeal": line["args"]["bonuses"].get("appeal", None),
                    "cp": line["args"]["bonuses"].get("conservation", None),
                    "rep": line["args"]["bonuses"].get("reputation", None),
                    "xtoken": line["args"]["bonuses"].get("xtoken", None),
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["sponsor_value_history"].append({
                    "move": move,
                    "round": game_state["round"],
                    "source": line["args"]["card_name"],
                    "money": line["args"]["bonuses"].get("money", None),
                    "appeal": line["args"]["bonuses"].get("appeal", None),
                    "cp": line["args"]["bonuses"].get("conservation", None),
                    "rep": line["args"]["bonuses"].get("reputation", None),
                    "xtoken": line["args"]["bonuses"].get("xtoken", None),
                })
        elif "source" in line["args"] and line["args"]["source"].upper() in SPONSORS:
            if line["args"]["player_id"] == p1_id:
                p1_info["sponsor_value_history"].append({
                    "move": move,
                    "round": game_state["round"],
                    "source": line["args"]["source"],
                    "money": line["args"]["bonuses"].get("money", None),
                    "appeal": line["args"]["bonuses"].get("appeal", None),
                    "cp": line["args"]["bonuses"].get("conservation", None),
                    "rep": line["args"]["bonuses"].get("reputation", None),
                    "xtoken": line["args"]["bonuses"].get("xtoken", None),
                })
            elif line["args"]["player_id"] == p2_id:
                p2_info["sponsor_value_history"].append({
                    "move": move,
                    "round": game_state["round"],
                    "source": line["args"]["source"],
                    "money": line["args"]["bonuses"].get("money", None),
                    "appeal": line["args"]["bonuses"].get("appeal", None),
                    "cp": line["args"]["bonuses"].get("conservation", None),
                    "rep": line["args"]["bonuses"].get("reputation", None),
                    "xtoken": line["args"]["bonuses"].get("xtoken", None),
                })
    # Money income history
    if "money" in line["args"]["bonuses"] and game_state["in_break_income"]:
        if line["args"]["player_id"] == p1_id:
            if "source" in line["args"] and line["args"]["source"] == "appeal income":
                p1_info["money_income_history"][-1]["appeal"] = line["args"]["bonuses"]["money"]
            elif "source" in line["args"] and line["args"]["source"] == "kiosk income":
                p1_info["money_income_history"][-1]["kiosk"] = line["args"]["bonuses"]["money"]
            elif "source" in line["args"] and line["args"]["source"] == "map income":
                p1_info["money_income_history"][-1]["map"] = line["args"]["bonuses"]["money"]
            else:
                p1_info["money_income_history"][-1]["sponsors"] = line["args"]["bonuses"]["money"]
            p1_info["money_income_history"][-1]["overall"] += line["args"]["bonuses"]["money"]
        elif line["args"]["player_id"] == p2_id:
            if "source" in line["args"] and line["args"]["source"] == "appeal income":
                p2_info["money_income_history"][-1]["appeal"] = line["args"]["bonuses"]["money"]
            elif "source" in line["args"] and line["args"]["source"] == "kiosk income":
                p2_info["money_income_history"][-1]["kiosk"] = line["args"]["bonuses"]["money"]
            elif "source" in line["args"] and line["args"]["source"] == "map income":
                p2_info["money_income_history"][-1]["map"] = line["args"]["bonuses"]["money"]
            else:
                p2_info["money_income_history"][-1]["sponsors"] = line["args"]["bonuses"]["money"]
            p2_info["money_income_history"][-1]["overall"] += line["args"]["bonuses"]["money"]
    # Money sponsors history
    if "source" in line["args"] and line["args"]["source"] == "Sponsors2 effect":
        if line["args"]["player_id"] == p1_id:
            p1_info["money_sponsors_history"].append({
                "move": move,
                "round": game_state["round"],
                "money": line["args"]["bonuses"].get("money", None)
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["money_sponsors_history"].append({
                "move": move,
                "round": game_state["round"],
                "money": line["args"]["bonuses"].get("money", None)
            })
    # X asso history
    if "source" in line["args"] and line["args"]["source"] == "Association3 effect":
        if line["args"]["player_id"] == p1_id:
            p1_info["x_asso_history"].append({
                "round": game_state["round"],
                "move": move
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["x_asso_history"].append({
                "round": game_state["round"],
                "move": move
            })
    # Endgame scoring
    if game_state["end_game_triggered"]:
        # Endgame scoring
        if "card_name" in line["args"] and line["args"]["card_name"].title() in END_GAMES:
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
        # Sponsors endgame scoring
        if not game_state["in_sponsors_action"] and (("card_name" in line["args"] and line["args"]["card_name"].title() not in END_GAMES) or ("source" in line["args"] and line["args"]["source"].title() not in END_GAMES)):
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


def endOfGame_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    game_state["end_game_triggered"] = True
    p1_info["breakpoint"].append({
        "move": move,
        "type": "cross",
    })
    p2_info["breakpoint"].append({
        "move": move,
        "type": "cross",
    })


def wazaSpecial_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if line["args"]["player_id"] == p1_id:
        p1_info["waza_special"] = line["args"]["type"]
    elif line["args"]["player_id"] == p2_id:
        p2_info["waza_special"] = line["args"]["type"]


def fillPool_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    for key, card in line["args"]["card_names"]["args"].items():
        if key.startswith("card_name_") and card["args"]["card_name"] not in p1_info["display_cards"]:
            p1_info["display_cards"].append(card["args"]["card_name"])
            p2_info["display_cards"].append(card["args"]["card_name"])


def donation_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    game_state["donation_count"] += 1
    if line["args"]["player_id"] == p1_id:
        game_state["p1_cp"] += 1
        p1_info["cp_history"].append({
            "move": move,
            "round": game_state["round"],
            "cp": game_state["p1_cp"]
        })
    elif line["args"]["player_id"] == p2_id:
        game_state["p2_cp"] += 1
        p2_info["cp_history"].append({
            "move": move,
            "round": game_state["round"],
            "cp": game_state["p2_cp"]
        })
    if isinstance(line["args"]["bonuses"], list):
        money = 0
    else:
        money = abs(line["args"]["bonuses"]["money"])
    if line["args"]["player_id"] == p1_id:
        p1_info["donation_history"].append({
            "round": game_state["round"],
            "move": move,
            "money": money,
            "order": game_state["donation_count"]
        })
    elif line["args"]["player_id"] == p2_id:
        p2_info["donation_history"].append({
            "round": game_state["round"],
            "move": move,
            "money": money,
            "order": game_state["donation_count"]
        })


def sponsorMagnet_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if "Sponsor magnet effect" in line["log"]:
        source = "Sponsor Magnet"
    elif "Animal magnet effect" in line["log"]:
        source = "Animal Magnet"
    elif "Sea animal magnet effect" in line["log"]:
        source = "Sea Animal Magnet"
    if line["args"]["player_id"] == p1_id:
        p1_info["cards_magneted"].append({
            "round": game_state["round"],
            "move": move,
            "cards": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
            "source": source
        })
        p1_info["cards_drawn"].extend([arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)])
        for args in line["args"]["card_names"]["args"].values():
            if isinstance(args, dict):
                p1_info["cards_life_cycle"].append({
                    "card": args["args"]["card_name"],
                    "acquired_round": game_state["round"],
                    "acquired_move": move,
                    "acquisition_method": source,
                    "played_round": None,
                    "played_move": None,
                    "discarded_round": None,
                    "discarded_move": None,
                })
    elif line["args"]["player_id"] == p2_id:
        p2_info["cards_magneted"].append({
            "round": game_state["round"],
            "move": move,
            "cards": [arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)],
            "source": source
        })
        p2_info["cards_drawn"].extend([arg["args"]["card_name"] for arg in line["args"]["card_names"]["args"].values() if isinstance(arg, dict)])
        for args in line["args"]["card_names"]["args"].values():
            if isinstance(args, dict):
                p2_info["cards_life_cycle"].append({
                    "card": args["args"]["card_name"],
                    "acquired_round": game_state["round"],
                    "acquired_move": move,
                    "acquisition_method": source,
                    "played_round": None,
                    "played_move": None,
                    "discarded_round": None,
                    "discarded_move": None,
                })


def startBreak_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    game_state["round"] += 1
    game_state["in_break_income"] = True
    p1_info["breakpoint"].append({
        "move": move,
        "type": "break_start",
    })
    p2_info["breakpoint"].append({
        "move": move,
        "type": "break_start",
    })
    p1_info["money_income_history"].append({
        "break": game_state["round"] - 1,
        "appeal": 0,
        "kiosk": 0,
        "map": 0,
        "sponsors": 0,
        "overall": 0,
    })
    p2_info["money_income_history"].append({
        "break": game_state["round"] - 1,
        "appeal": 0,
        "kiosk": 0,
        "map": 0,
        "sponsors": 0,
        "overall": 0,
    })


def finishBreak_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    game_state["in_break_income"] = False
    p1_info["breakpoint"].append({
        "move": move,
        "type": "break_end",
    })
    p2_info["breakpoint"].append({
        "move": move,
        "type": "break_end",
    })


def chooseActionCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Turn history
    if line["args"]["player_id"] == p1_id:
        if len(p1_info["turn_history"]) == 0 or (len(p1_info["turn_history"]) and p1_info["turn_history"][-1]["end_move"]):
            p1_info["turn_history"].append({
                "turn": len(p1_info["turn_history"]) + 1,
                "start_move": move,
                "end_move": None,
            })
        if len(p2_info["turn_history"]) and not p2_info["turn_history"][-1]["end_move"]:
            p2_info["turn_history"][-1]["end_move"] = move - 1
    elif line["args"]["player_id"] == p2_id:
        if len(p2_info["turn_history"]) == 0 or (len(p2_info["turn_history"]) and p2_info["turn_history"][-1]["end_move"]):
            p2_info["turn_history"].append({
                "turn": len(p2_info["turn_history"]) + 1,
                "start_move": move,
                "end_move": None,
            })
        if len(p1_info["turn_history"]) and not p1_info["turn_history"][-1]["end_move"]:
            p1_info["turn_history"][-1]["end_move"] = move - 1
    # Hypno handling
    if game_state["in_hypno"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["hypno_history"][-1]["action"] = line["args"]["actionCard"]["type"]
            p1_info["hypno_history"][-1]["strength"] = line["args"]["strength"]
            p1_info["hypno_history"][-1]["x_token_spent"] = int(p1_info["hypno_history"][-1]["strength"]) - line["args"]["actionCard"]["strength"]
        elif line["args"]["player_id"] == p2_id:
            p2_info["hypno_history"][-1]["action"] = line["args"]["actionCard"]["type"]
            p2_info["hypno_history"][-1]["strength"] = line["args"]["strength"]
            p2_info["hypno_history"][-1]["x_token_spent"] = int(p2_info["hypno_history"][-1]["strength"]) - line["args"]["actionCard"]["strength"]
        game_state["in_hypno"] = False
    # Animals action
    if line["args"]["action_card_type"] == "Animals":
        game_state["in_animals_action"] = True
        if line["args"]["player_id"] == p1_id:
            p1_info["animals_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["animals_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
            })
    # Sponsors action
    if line["args"]["action_card_type"] == "Sponsors":
        game_state["in_sponsors_action"] = True
        if line["args"]["player_id"] == p1_id:
            p1_info["sponsors_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["sponsors_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
            })
    # Asso action
    if line["args"]["action_card_type"] == "Association":
        game_state["in_asso_action"] = True
        if line["args"]["player_id"] == p1_id:
            p1_info["association_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
                "partner_zoo": None,
                "university": None,
                "take_2_rep": None,
                "project": None,
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["association_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
                "partner_zoo": None,
                "university": None,
                "take_2_rep": False,
                "project": None,
            })
    # Build action
    if line["args"]["action_card_type"] == "Build":
        game_state["in_build_action"] = True
        if line["args"]["player_id"] == p1_id:
            p1_info["build_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
                "1_size": [],
                "2_size": [],
                "3_size": [],
                "4_size": [],
                "5_size": [],
                "petting_zoo": [],
                "small_aquarium": [],
                "large_aquarium": [],
                "reptile_house": [],
                "aviary": [],
                "kiosk": [],
                "pavilion": [],
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["build_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
                "1_size": [],
                "2_size": [],
                "3_size": [],
                "4_size": [],
                "5_size": [],
                "petting_zoo": [],
                "small_aquarium": [],
                "large_aquarium": [],
                "reptile_house": [],
                "aviary": [],
                "kiosk": [],
                "pavilion": [],
            })
    # Cards action
    if line["args"]["action_card_type"] == "Cards":
        game_state["in_cards_action"] = True
        if line["args"]["player_id"] == p1_id:
            p1_info["cards_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["cards_action_history"].append({
                "move": move,
                "round": game_state["round"],
                "strength": line["args"]["strength"],
                "x_token_spent": int(line["args"]["strength"]) - int(line["args"]["actionCard"]["strength"]),
                "upgraded": line["args"]["action_card_level"] == "II",
            })
    if len( game_state["action_cards_id_map"]) < 10:
        action_card_id = line["args"]["actionCard"]["id"]
        action_card_type = line["args"]["actionCard"]["type"]
        game_state["action_cards_id_map"][action_card_id] = action_card_type
    # Lake determination
    if game_state["p1_in_lake_determination"] or game_state["p2_in_lake_determination"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["lake_determination"] = {
                "round": game_state["round"],
                "move": move,
                "action": line["args"]["action_card_name"]
            }
            game_state["p1_in_lake_determination"] = False
        elif line["args"]["player_id"] == p2_id:
            p2_info["lake_determination"] = {
                "round": game_state["round"],
                "move": move,
                "action": line["args"]["action_card_name"]
            }
            game_state["p2_in_lake_determination"] = False


def actionCardCleanup_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log, map_info, table_id):
    game_state["in_animals_action"] = False
    game_state["in_asso_action"] = False
    game_state["in_sponsors_action"] = False
    game_state["in_build_action"] = False
    game_state["in_cards_action"] = False
    game_state["current_played_animals"] = []
    if line["args"]["player_id"] == p1_id:
        if (not len(p1_info["turn_history"]) or p1_info["turn_history"][-1]["end_move"]) and log["data"][0]["type"] == "getBonuses":
            p1_info["turn_history"].append({
                "turn": len(p1_info["turn_history"]) + 1,
                "start_move": move,
                "end_move": move,
            })
        if len(p2_info["turn_history"]) and not p2_info["turn_history"][-1]["end_move"]:
            p2_info["turn_history"][-1]["end_move"] = move - 1
    elif line["args"]["player_id"] == p2_id:
        if (not len(p2_info["turn_history"]) or p2_info["turn_history"][-1]["end_move"]) and log["data"][0]["type"] == "getBonuses":
            p2_info["turn_history"].append({
                "turn": len(p2_info["turn_history"]) + 1,
                "start_move": move,
                "end_move": move,
            })
        if len(p1_info["turn_history"]) and not p1_info["turn_history"][-1]["end_move"]:
            p1_info["turn_history"][-1]["end_move"] = move - 1
    # X back
    if log["data"][0]["type"] == "getBonuses" and "bonuses" in log["data"][0]["args"] and "xtoken" in log["data"][0]["args"]["bonuses"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["xback_history"].append({
                "move": move,
                "round": game_state["round"],
                "action": line["args"]["action_card_name"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["xback_history"].append({
                "move": move,
                "round": game_state["round"],
                "action": line["args"]["action_card_name"]
            })
        # Hypno x back
        if game_state["in_hypno"]:
            game_state["in_hypno"] = False
            if line["args"]["player_id"] == p1_id:
                p2_info["hypno_history"][-1]["action"] = "x-back"
                p2_info["hypno_history"][-1]["strength"] = 0
                p2_info["hypno_history"][-1]["x_token_spent"] = 0
            elif line["args"]["player_id"] == p2_id:
                p1_info["hypno_history"][-1]["action"] = "x-back"
                p1_info["hypno_history"][-1]["strength"] = 0
                p1_info["hypno_history"][-1]["x_token_spent"] = 0
        # Lake determination x back
        if game_state["p1_in_lake_determination"] or game_state["p2_in_lake_determination"]:
            if line["args"]["player_id"] == p1_id:
                p1_info["lake_determination"] = {
                    "round": game_state["round"],
                    "move": move,
                    "action": "xback"
                }
                game_state["p1_in_lake_determination"] = False
            elif line["args"]["player_id"] == p2_id:
                p2_info["lake_determination"] = {
                    "round": game_state["round"],
                    "move": move,
                    "action": "xback"
                }
                game_state["p2_in_lake_determination"] = False
    # Boost history
    if "Boost effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["boost_history"].append({
                "round": game_state["round"],
                "move": move,
                "action": line["args"]["action_card_name"],
                "strength": line["args"]["position"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["boost_history"].append({
                "round": game_state["round"],
                "move": move,
                "action": line["args"]["action_card_name"],
                "strength": line["args"]["position"]
            })
    # Clever history
    if "Clever effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["clever_history"].append({
                "round": game_state["round"],
                "move": move,
                "action": line["args"]["action_card_name"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["clever_history"].append({
                "round": game_state["round"],
                "move": move,
                "action": line["args"]["action_card_name"]
            })
    # Project rewards edge case handling and clean up
    if game_state["doing_project"]:
        game_state["current_project_reward"]["round"] = game_state["round"]
        if "reward" not in game_state["current_project_reward"]:
            if map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 6"):
                game_state["current_project_reward"]["reward"] = "Clever"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 9"):
                game_state["current_project_reward"]["reward"] = "Remove Continent Cube"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 11"):
                game_state["current_project_reward"]["reward"] = "Upgrade"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 12"):
                game_state["current_project_reward"]["reward"] = "Animal Magnet"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 13"):
                game_state["current_project_reward"]["reward"] = "Adapt 3"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 14"):
                game_state["current_project_reward"]["reward"] = "Play a person sponsor"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 7"):
                game_state["current_project_reward"]["reward"] = "Pouching"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 10"):
                game_state["current_project_reward"]["reward"] = "2 Reputation"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 4"):
                game_state["current_project_reward"]["reward"] = "University"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 8"):
                game_state["current_project_reward"]["reward"] = "Partner Zoo"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 5"):
                game_state["current_project_reward"]["reward"] = "Aviary/Reptile House"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map 1"):
                game_state["current_project_reward"]["reward"] = "Marketing"
            elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map T1"):
                game_state["current_project_reward"]["reward"] = "3 Reputation"
        if game_state["current_project_reward"]["player_id"] == p1_id:
            if "reward" not in game_state["current_project_reward"] and len(p1_info["project_rewards"]) == 6:
                taken_rewards = set(r["reward"] for r in p1_info["project_rewards"])
                game_state["current_project_reward"]["reward"] = list(BASE_PROJECT_REWARDS - taken_rewards)[0]
            del game_state["current_project_reward"]["player_id"]
            game_state["current_project_reward"]["order"] = len(p1_info["project_rewards"]) + 1
            p1_info["project_rewards"].append(game_state["current_project_reward"])
        elif game_state["current_project_reward"]["player_id"] == p2_id:
            if "reward" not in game_state["current_project_reward"] and len(p2_info["project_rewards"]) == 6:
                taken_rewards = set(r["reward"] for r in p2_info["project_rewards"])
                game_state["current_project_reward"]["reward"] = list(BASE_PROJECT_REWARDS - taken_rewards)[0]
            del game_state["current_project_reward"]["player_id"]
            game_state["current_project_reward"]["order"] = len(p2_info["project_rewards"]) + 1
            p2_info["project_rewards"].append(game_state["current_project_reward"])
        game_state["doing_project"] = False
        game_state["current_project_reward"] = {}


def finalScoring_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if not p1_info["turn_history"][-1]["end_move"]:
        p1_info["turn_history"][-1]["end_move"] = move
    if not p2_info["turn_history"][-1]["end_move"]:
        p2_info["turn_history"][-1]["end_move"] = move


def snapCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if "snaps" in line["log"]:
        source = None
        if game_state["in_break_income"] or game_state["doing_project"]:
            source = "Snap Income"
        elif game_state["in_animals_action"]:
            if line["args"]["player_id"] == p1_id and game_state["p1_played_waza_small"] and all(animal.upper() in SMALL_ANIMALS for animal in game_state["current_played_animals"]):
                source = "Waza Small"
            elif line["args"]["player_id"] == p2_id and game_state["p2_played_waza_small"] and all(animal.upper() in SMALL_ANIMALS for animal in game_state["current_played_animals"]):
                source = "Waza Small"
            elif any(animal.upper() in SNAPPING_ANIMALS for animal in game_state["current_played_animals"]):
                source = "Snap Animal"
        elif game_state["in_sponsors_action"]:
            source = "Marketing Sponsors"
        else:
            source = "Manual Snap"
        if line["args"]["player_id"] == p1_id:
            p1_info["snap_history"].append({
                "move": move,
                "round": game_state["round"],
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "source": source
            })
            p1_info["cards_life_cycle"].append({
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "acquired_round": game_state["round"],
                "acquired_move": move,
                "acquisition_method": source,
                "played_round": None,
                "played_move": None,
                "discarded_round": None,
                "discarded_move": None,
            })
            if source == "Marketing Sponsors":
                p1_info["snap_sponsors_history"][-1]["card"] = line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
        elif line["args"]["player_id"] == p2_id:
            p2_info["snap_history"].append({
                "move": move,
                "round": game_state["round"],
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "source": source
            })
            p2_info["cards_life_cycle"].append({
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "acquired_round": game_state["round"],
                "acquired_move": move,
                "acquisition_method": source,
                "played_round": None,
                "played_move": None,
                "discarded_round": None,
                "discarded_move": None,
            })
            if source == "Marketing Sponsors":
                p2_info["snap_sponsors_history"][-1]["card"] = line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]


def cutDown_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if line["args"]["player_id"] == p1_id:
        _location = None
        for x in p1_info["building_history"]:
            if str(x["id"]) == line["args"]["buildingId"]:
                _location = x["location"]
        p1_info["cutdown_history"].append({
            "round": game_state["round"],
            "move": move,
            "size": line["args"]["size"],
            "location": _location
        })
    elif line["args"]["player_id"] == p2_id:
        _location = None
        for x in p2_info["building_history"]:
            if str(x["id"]) == line["args"]["buildingId"]:
                _location = x["location"]
        p2_info["cutdown_history"].append({
            "round": game_state["round"],
            "move": move,
            "size": line["args"]["size"],
            "location": _location
        })


def pilfering_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    game_state["in_pilfer"] = True
    if "player_name3" in line["args"] and line["args"]["player_name3"] and "and" in line["log"]:
        game_state["in_double_pilfer"] = True
    if line["args"]["player_id"] == p1_id:
        p1_info["pilfer_history"].append({
            "round": game_state["round"],
            "move": move,
            "double_pilfer": game_state["in_double_pilfer"],
            "cards": [],
            "money": 0
        })
    if line["args"]["player_id"] == p2_id:
        p2_info["pilfer_history"].append({
            "round": game_state["round"],
            "move": move,
            "double_pilfer": game_state["in_double_pilfer"],
            "cards": [],
            "money": 0
        })


def pilferingMoney_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if game_state["in_pilfer"] and game_state["in_double_pilfer"]:
        game_state["in_double_pilfer"] = False
    elif game_state["in_pilfer"]:
        game_state["in_pilfer"] = False
    if line["args"]["player_id2"] == p1_id:
        p1_info["pilfer_history"][-1]["money"] += 5
    elif line["args"]["player_id2"] == p2_id:
        p2_info["pilfer_history"][-1]["money"] += 5


def increaseSize_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if line["args"]["player_id"] == p1_id:
        p1_info["conference_aus_history"].append({
            "round": game_state["round"],
            "move": move,
            "old_size": line["args"]["building"]["type"],
            "old_location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"]),
            "new_size": line["args"]["newBuilding"]["type"],
            "new_location": _format_location(line["args"]["newBuilding"]["x"], line["args"]["newBuilding"]["y"], line["args"]["newBuilding"]["rotation"]),
        })
    elif line["args"]["player_id"] == p2_id:
        p2_info["conference_aus_history"].append({
            "round": game_state["round"],
            "move": move,
            "old_size": line["args"]["building"]["type"],
            "old_location": _format_location(line["args"]["building"]["x"], line["args"]["building"]["y"], line["args"]["building"]["rotation"]),
            "new_size": line["args"]["newBuilding"]["type"],
            "new_location": _format_location(line["args"]["newBuilding"]["x"], line["args"]["newBuilding"]["y"], line["args"]["newBuilding"]["rotation"]),
        })


def discardTokens_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Breeding token history
    if "from sponsor card" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["breeding_token_history"].append({
                "round": game_state["round"],
                "move": move
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["breeding_token_history"].append({
                "round": game_state["round"],
                "move": move
            })


def discardCardsOnDisplay_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Expedition history
    if "an expedition" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["expedition_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["expedition_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"]
            })


def addMeeples_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Constriction history
    if "Constriction effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["constriction_history"].append({
                "round": game_state["round"],
                "move": move,
                "actions": [game_state["action_cards_id_map"][int(x["location"].split("_")[-1])] for x in line["args"]["meeples"]]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["constriction_history"].append({
                "round": game_state["round"],
                "move": move,
                "actions": [game_state["action_cards_id_map"][int(x["location"].split("_")[-1])] for x in line["args"]["meeples"]]
            })
    # Venom history
    if "Venom effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["venom_history"].append({
                "round": game_state["round"],
                "move": move,
                "actions": [game_state["action_cards_id_map"][int(x["location"].split("_")[-1])] for x in line["args"]["meeples"]]
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["venom_history"].append({
                "round": game_state["round"],
                "move": move,
                "actions": [game_state["action_cards_id_map"][int(x["location"].split("_")[-1])] for x in line["args"]["meeples"]]
            })


def hypnosis_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    game_state["in_hypno"] = True
    if line["args"]["player_id"] == p1_id:
        p1_info["hypno_history"].append({
            "round": game_state["round"],
            "move": move
        })
    elif line["args"]["player_id"] == p2_id:
        p2_info["hypno_history"].append({
            "round": game_state["round"],
            "move": move
        })


def midmessage_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log, data_idx):
    # Lake determination
    if "gets an extra action" in line["log"] and "source" in line["args"] and line["args"]["source"] == "map bonus space":
        if line["args"]["player_id"] == p1_id:
            p1_info["project_rewards"][-1]["reward"] = "Determination"
            game_state["p1_in_lake_determination"] = True
        elif line["args"]["player_id"] == p2_id:
            p2_info["project_rewards"][-1]["reward"] = "Determination"
            game_state["p2_in_lake_determination"] = True
    # Pav build history
    if "uses Build1 effect" in line["log"]:
        cost = log["data"][data_idx+1]["args"]["amount_money"]
        if line["args"]["player_id"] == p1_id:
            p1_info["pav_build_history"].append({
                "round": game_state["round"],
                "move": move,
                "cost": cost
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["pav_build_history"].append({
                "round": game_state["round"],
                "move": move,
                "cost": cost
            })
    # Kiosk build history
    if "uses Build2 effect" in line["log"]:
        cost = log["data"][data_idx+1]["args"]["amount_money"]
        if line["args"]["player_id"] == p1_id:
            p1_info["kiosk_build_history"].append({
                "round": game_state["round"],
                "move": move,
                "cost": cost
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["kiosk_build_history"].append({
                "round": game_state["round"],
                "move": move,
                "cost": cost
            })
    # Terrain build history
    if "uses Build4 effect" in line["log"]:
        cost = log["data"][data_idx+1]["args"]["amount_money"]
        size = log["data"][data_idx+1]["args"]["building"]["size"]
        upgraded = cost == size * 2
        if line["args"]["player_id"] == p1_id:
            p1_info["terrain_build_history"].append({
                "round": game_state["round"],
                "move": move,
                "upgraded": upgraded
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["terrain_build_history"].append({
                "round": game_state["round"],
                "move": move,
                "upgraded": upgraded
            })
    # Hire asso history
    if "uses Association2 effect to reduce the strength of the task" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["hire_asso_history"].append({
                "round": game_state["round"],
                "move": move
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["hire_asso_history"].append({
                "round": game_state["round"],
                "move": move
            })


def pStoreCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Store history
    if "Map 11 Effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["store_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "store": True
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["store_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "store": True
            })


def pUnstoreCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    # Unstore history
    if "Map 11 Effect" in line["log"]:
        if line["args"]["player_id"] == p1_id:
            p1_info["store_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "store": False
            })
        elif line["args"]["player_id"] == p2_id:
            p2_info["store_history"].append({
                "round": game_state["round"],
                "move": move,
                "card": line["args"]["card_names"]["args"]["card_name_0"]["args"]["card_name"],
                "store": False
            })


def simpleNode_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move):
    if "End of game" in line["log"]:
        p1_info["breakpoint"].append({
            "move": move,
            "type": "lastmove",
        })
        p2_info["breakpoint"].append({
            "move": move,
            "type": "lastmove",
        })