import copy

from const import *
from event_handlers import *


def parse_log(log_data, map_info):
    logs = log_data["logs"]
    p1_id, p2_id = log_data["players"][0]["id"], log_data["players"][1]["id"]
    p1_name, p2_name = log_data["players"][0]["name"], log_data["players"][1]["name"]
    table_id = int(logs[0]["table_id"])
    if table_id not in map_info:
        return None, None
    game_state = {
        "found_p1_starting_strength": False,
        "found_p2_starting_strength": False,
        "end_game_triggered": False,
        "p1_cp": 0,
        "p2_cp": 0,
        "p1_appeal": 0,
        "p2_appeal": 0,
        "p1_rep": 1,
        "p2_rep": 1,
        "p1_xtoken": 0,
        "p2_xtoken": 0,
        "round": 1,
        "donation_count": 0,
        "in_break_income": False,
        "in_animals_action": False,
        "in_sponsors_action": False,
        "in_cards_action": False,
        "in_build_action": False,
        "action_cards_id_map": {},
        "p1_in_determination": False,
        "p2_in_determination": False,
        "determination_source": None,
        "p1_played_waza_small": False,
        "p2_played_waza_small": False,
        "current_played_animals": [],
        "doing_project": False,
        "in_pilfer": False,
        "in_double_pilfer": False,
        "in_hypno": False,
        "in_snap_sponsor": False,
        "current_project_reward": {},
        "snapping_handsize_token": False,
        "in_deter_asso": False,
        "symbiosis_shark_attack": False,
        "paid_for_clever_cards": False,
        "shark_attacking_marked_cards": False,
        "shark_attacking_player_id": None,
        "in_engineer_effect": False,
        "qlab_owner_id": None,
        "in_marketing_action": False,
        "base_marketing_token": False,
        "obs_marketing": False,
        "in_marketing_sponsors": False,
        "in_mw_marketing_token": False,
        "ignore_conditions_bonus_active": False,
        "p1_reef_animals": [],
        "p2_reef_animals": [],
        "in_reef_effect": False,
    }
    p1_info = copy.deepcopy(PLAYER_INFO)
    p1_info["player"], p1_info["player_id"], p1_info["table_id"] = p1_name, p1_id, table_id
    p2_info = copy.deepcopy(PLAYER_INFO)
    p2_info["player"], p2_info["player_id"], p2_info["table_id"] = p2_name, p2_id, table_id
    
    prev_line, prev_prev_line = None, None

    for log_idx, log in enumerate(logs):
        try:
            move = int(log["move_id"])
        except Exception:
            move = 0
        for data_idx, line in enumerate(log["data"]):
            # Starting actions for MW
            if line["type"] == "setupActionCards":
                setupActionCards_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            # Starting actions for base
            if line["type"] == "gameStateChange" and line["args"]["type"] == "activeplayer" and line["args"]["args"] and "strengths" in line["args"]["args"]:
                gameStateChange_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "pDrawCards":
                pDrawCards_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, map_info, table_id)
            elif line["type"] == "pDiscardCards":
                pDiscardCards_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "upgradeCard":
                upgradeCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "releaseAnimal":
                releaseAnimal_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "buyAnimal":
                buyAnimal_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "playSponsor":
                playSponsor_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, map_info, table_id)
            elif line["type"] == "buyBuilding":
                buyBuilding_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "slideMeeples":
                slideMeeples_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, prev_line)
            elif line["type"] == "advanceBreak":
                advanceBreak_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "takeBonus":
                takeBonus_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "updateInitialActionCardSelection" or line["type"] == "updateInitialActionCardsKeep":
                updateInitialActionCardSelection_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log)
            elif line["type"] == "endOfGame":
                endOfGame_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "wazaSpecial":
                wazaSpecial_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "fillPool":
                fillPool_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "donation":
                donation_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "sponsorMagnet":
                sponsorMagnet_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "startBreak":
                startBreak_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "finishBreak":
                finishBreak_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "chooseActionCard":
                chooseActionCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "actionCardCleanup":
                actionCardCleanup_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log, map_info, table_id)
            elif line["type"] == "finalScoring":
                finalScoring_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "snapCard":
                snapCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "getBonuses":
                getBonuses_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, map_info, table_id)
            elif line["type"] == "cutDown":
                cutDown_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "pilfering":
                pilfering_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "pilferingMoney":
                pilferingMoney_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "increaseSize":
                increaseSize_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "discardTokens":
                discardTokens_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log, data_idx)
            elif line["type"] == "discardCardsOnDisplay":
                discardCardsOnDisplay_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "addMeeples":
                addMeeples_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "hypnosis":
                hypnosis_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "midmessage":
                midmessage_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move, log, data_idx)
            elif line["type"] == "pStoreCard":
                pStoreCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "pUnstoreCard":
                pUnstoreCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "simpleNode":
                simpleNode_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "markCard":
                markCard_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "markAssign":
                markAssign_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)
            elif line["type"] == "gainMarked":
                gainMarked_handler(line, p1_info, p2_info, p1_id, p2_id, game_state, move)

            # Project rewards
            if game_state["doing_project"] and "reward" not in game_state["current_project_reward"]:
                if line["type"] == "buyBuilding" and "building" in line["args"] and line["args"]["building"]["type"] == "size-2":
                    game_state["current_project_reward"]["reward"] = "2-size"
                elif line["type"] == "cutDown":
                    game_state["current_project_reward"]["reward"] = "Cut Down"
                elif line["type"] == "getBonuses" and "source" in line["args"] and line["args"]["source"] == "map bonus space":
                    if "money" in line["args"]["bonuses"] and line["args"]["bonuses"]["money"] == 12:
                        game_state["current_project_reward"]["reward"] = "12 Money"
                    elif "money" in line["args"]["bonuses"] and line["args"]["bonuses"]["money"] == 5:
                        game_state["current_project_reward"]["reward"] = "5 Money"
                    elif "xtoken" in line["args"]["bonuses"] and line["args"]["bonuses"]["xtoken"] >= 1:
                        game_state["current_project_reward"]["reward"] = "3 X Token"
                    elif "conservation" in line["args"]["bonuses"] and line["args"]["bonuses"]["conservation"] == 1:
                        game_state["current_project_reward"]["reward"] = "1 CP"
                    elif "reputation" in line["args"]["bonuses"] and line["args"]["bonuses"]["reputation"] == 3:
                        game_state["current_project_reward"]["reward"] = "3 Reputation"
                elif map_info[table_id][game_state["current_project_reward"]["player_id"]].startswith("Map T1") and \
                    (
                        (line["type"] == "snapCard" and line["log"].endswith("in reputation range from the display")) or \
                        (line["type"] == "pDrawCards" and line["log"].endswith("from the deck"))
                    ):
                    game_state["current_project_reward"]["reward"] = "Draw from range"
                elif line["type"] == "snapCard" and "snaps" in line["log"] and not game_state["snapping_handsize_token"]:
                    game_state["current_project_reward"]["reward"] = "Snapping"
                elif line["type"] == "slideMeeples" and "gains a new Association worker" in line["log"]:
                    if data_idx > 0 and not (log["data"][data_idx-1]["type"] == "takeBonus" and log["data"][data_idx-1]["args"]["bonus_desc"]["args"]["bonus_type"] == "add-worker"):
                        game_state["current_project_reward"]["reward"] = "Worker"
                    elif data_idx == 0:
                        game_state["current_project_reward"]["reward"] = "Worker"
                if game_state["snapping_handsize_token"] and "reward" in game_state["current_project_reward"]:
                    game_state["snapping_handsize_token"] = False
            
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

    # Delete money_income_history overall 0 income
    for entry in p1_info["money_income_history"][:]:
        if entry["overall"] == 0:
            p1_info["money_income_history"].remove(entry)
    for entry in p2_info["money_income_history"][:]:
        if entry["overall"] == 0:
            p2_info["money_income_history"].remove(entry)

    # Handle case where the only endgame kept is 0 cp
    if not(p1_info["endgame_scores"]):
        kept_endgame = set(p1_info["endgame"]) - set(p1_info["discarded_endgame"])
        p1_info["endgame_scores"] = [{"endgame": list(kept_endgame)[0], "cp": 0}]
    if not(p2_info["endgame_scores"]):
        kept_endgame = set(p2_info["endgame"]) - set(p2_info["discarded_endgame"])
        p2_info["endgame_scores"] = [{"endgame": list(kept_endgame)[0], "cp": 0}]
    return p1_info, p2_info
