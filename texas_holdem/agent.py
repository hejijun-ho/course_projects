from game.players import BasePokerPlayer  # depends only on poker-shapes
import random
import copy

class CallPlayer(BasePokerPlayer):
    def __init__(self):
        self.hided_opponent = False
        # self.bluff_dict = {}
    def declare_action(self, valid_actions, hole_card, round_state):
        print(f"\n--------my_lose_quota------{self.my_lose_quota}------------------\n")  # resolve "self.my_lose_quota" !!!
        call_action = next((a for a in valid_actions if a['action'] == 'call'), None)
        call_amount = call_action['amount'] if call_action else 0
        raise_action = next((a for a in valid_actions if a['action'] == 'raise'), None)
        if self.can_always_fold == True:
            print(f"@@@@@@@@@@@@@@@@@@@ has won @@@@@@@@@@@@@@@@@@@@@@@")
            return self.modified_fold(call_amount)
        if self.lose_now:  # to prevent stack decreasing after my lose
            print(f"-------------------game ends here !!! -------round {self.round_count} ---------")
            return self.modified_fold(call_amount)
        
        # alive_players = [
        #     seat for seat in round_state['seats']
        #     if seat['stack'] > 0 and seat['state'] != 'folded'
        # ]
        # num_alive = len(alive_players)
        if len(round_state['seats']) > 2:
            return self.modified_fold(call_amount)
        
            # print(f"-----------bluff_dict-----{self.bluff_dict}-------------------------------\n\n")
            # print(f"-----------raise_rate_dict-----{self.raise_rate_dict}-------------------------------\n\n")
        
        bluff_values = [stages[round_state['street']] for pid, stages in self.bluff_dict.items() if pid != self.uuid]
        max_bluff_prob = max(bluff_values) if bluff_values else 0
        
        self.hided_opponent = False
        for uuid in self.raise_rate_dict:
            if uuid == self.uuid:
                continue
            hided_valueT = self.raise_rate_dict[uuid]['turn'] - (self.raise_rate_dict[uuid]['flop'] + self.raise_rate_dict[uuid]['preflop'])
            hided_valueR = self.raise_rate_dict[uuid]['river'] - (self.raise_rate_dict[uuid]['turn'] + self.raise_rate_dict[uuid]['flop'])
            if hided_valueR > 0.5 or hided_valueT > 0.5:
                self.hided_opponent = True
                break
        
        self.hole_card = hole_card
        self.street = round_state["street"]
        community_card = round_state.get("community_card", [])

        rank_strength = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
                         '7': 7, '8': 8, '9': 9, 'T': 10,
                         'J': 11, 'Q': 12, 'K': 13, 'A': 14}

        s1, r1 = hole_card[0][0], hole_card[0][1]
        s2, r2 = hole_card[1][0], hole_card[1][1]
        v1, v2 = rank_strength[r1], rank_strength[r2]
        is_pair = (r1 == r2)
        is_suited = (s1 == s2)
        high_card = max(v1, v2)
        low_card = min(v1, v2)

        hand_strength = 0
        if is_pair:
            hand_strength += 3
        if is_suited:
            hand_strength += 1
        if high_card >= 11:
            hand_strength += 2
        elif high_card >= 8:
            hand_strength += 1
        if high_card - low_card == 1:
            hand_strength += 1  # connectors get small bonus

        call_action = next((a for a in valid_actions if a['action'] == 'call'), None)
        raise_action = next((a for a in valid_actions if a['action'] == 'raise'), None)
        call_amount = call_action['amount'] if call_action else 0
        pot = round_state['pot']['main']['amount']
        # print(f"+++++++++++pot == {pot}+++++++++++++")
        pressure_ratio = call_amount / (pot + 1)

        post_semi_win = self.check_winner_existence(round_state, 0)  # (now situation)
        self.semi_win_exists = self.check_winner_existence(round_state, call_amount - self.in_pot)  # diff call/raise - last  (next situation)  再加多少錢進去的話
        my_stack = next((seat['stack'] for seat in round_state['seats'] if seat['uuid'] == uuid), None)
        min_mywin_raise = self.min_mywin_raise_amount(round_state, call_amount, raise_action['amount']['min'], raise_action['amount']['max'], pot, my_stack)
        # print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!! min_oppowin_raise !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!1")
        # min_oppowin_raise = self.min_oppowin_raise_amount(round_state, call_amount, raise_action['amount']['min'], raise_action['amount']['max'], pot)  # test before used
        # if min_oppowin_raise == -1:
        #     min_oppowin_raise = raise_action['amount']['max']
        # print(f"!!!!!!!!!!!!!!!!!!!!!!!!!!!!! min_oppowin_raise !!!!!!!!!!!!!!!!{min_oppowin_raise}!!!!!!!!!!!!!!!!!!1")
        if min_mywin_raise == -1:  # the value doesn't exist
            min_mywin_raise = raise_action['amount']['max']
        # print(f"~~~~~~~~min_mywin_raise~~~~~~~~{min_mywin_raise}~~~~~~~~~~~")
        # print(f"~~~~~~~~~~~~~~~~~~~{call_amount - self.in_pot}~~~~~~~~~~~~~~~////~")
        #                             # {pid1:{'preflop':..., 'flop':..., ...}, pid2:{}}  regardless of self.uuid
        # bluff_values = [stages[round_state['street']] for stages in self.bluff_dict.values()]
        # max_bluff_prob = max(bluff_values) if bluff_values else 0
        bluff_values = [stages[round_state['street']] for pid, stages in self.bluff_dict.items() if pid != self.uuid]
        max_bluff_prob = max(bluff_values) if bluff_values else 0
            # print(f"==========={round_state['street']} :: {max_bluff_prob}========{self.bluff_dict}=========")
        regard_bluff_val = 0
        if max_bluff_prob > 0.5:
            regard_bluff_val = (max_bluff_prob - 0.5) / 0.5
        is_bluff = False
        if random.random() < regard_bluff_val:
            is_bluff = True
        blur_bluff = 1
        # if is_bluff == False:
        win_prob = simulate_game(hole_card, community_card, round_state)  # prob of win
        print(f"\n^^^^^^^^^^^^^win_prob^^{win_prob}^^^^<{self.street}>^^^^^\n\n")
        faked_win_prob = {'preflop':1 , 'flop':0.7, 'turn':0.9, 'river':0.95}
        safety_bluff_win_prob = {'preflop':0.3, 'flop':0.3, 'turn':0.45, 'river':0.55}
        if self.street == 'preflop':
            # my_bluff_prob = max((100 - self.my_lose_quota) / 100, 0)
            my_bluff_prob = max(2 ** (1 - self.my_lose_quota / 125) - 1, 0)
            # print(f"--------bluff_prob--------{my_bluff_prob}-------------")
            safe_bluff = self.bluff_safety_test(win_prob, faked_win_prob, safety_bluff_win_prob)
            # print(f"------||--safe_bluff------||--{safe_bluff}-------------")
            if random.random() < my_bluff_prob and safe_bluff:
                print("====== Let's bluff!! ======")
                self.lets_bluff = True
        elif self.bluff_safety_test(win_prob, faked_win_prob, safety_bluff_win_prob):
            self.lets_bluff = False
        
        
        if self.street == 'preflop':
            # print(f"===================preflop=======================")
            # if self.lose_now:  # to prevent stack decreasing after my lose
            #     print(f"-------------------game ends here !!! -------round {self.round_count} ---------")
            #     return self.modified_fold(call_amount)
            # thresholds = [  # money, win_rate
            #     (self.my_lose_quota, 0.7),
            #     (self.my_lose_quota / 2, 0.65),
            #     (self.my_lose_quota / 4, 0.5)
            # ]
            thresholds = [  # money, win_rate
                (self.my_lose_quota, 0.7),
                (self.my_lose_quota / 2, 0.55),
                (self.my_lose_quota / 4, 0.5)
            ]
            fold_thres = 0.2 # for win_prob
            for mn_thresh, wp_thresh in thresholds:
                if post_semi_win == True:
                    print("~~~~~~~~~~~~may lose~~~~~PreFlop~~~~~~~:(======:(")
                    break
                if (call_amount >= mn_thresh or (post_semi_win == False and self.semi_win_exists == True)) and win_prob < wp_thresh:
                    return self.modified_fold(call_amount)
                if win_prob < fold_thres:
                    return self.modified_fold(call_amount)
                
            # if pressure_ratio > 1.5 and hand_strength < 6 and post_semi_win == False:  # old version below
            #     return self.modified_fold(call_amount)

            if hand_strength >= 5:
                amount = raise_action['amount']
                raise_value = amount['min']
                self.in_pot = raise_value
                return 'raise', raise_value
            else:
                self.in_pot = call_amount
                return 'call', call_amount
            
        else:  # other street cases
            # print("==============fffflop==========================")
            eval_rank = evaluate_hand(hole_card, community_card)
            if self.lets_bluff:
                win_prob = faked_win_prob[self.street]
            raise_value = min(raise_action['amount']['min'] + (win_prob - 0.8) * 100 * 10, raise_action['amount']['max'])
            raise_value = min(raise_value, min_mywin_raise)
            # raise_value = min(raise_value, min_oppowin_raise - 10)
            # raise_value = max(raise_action['amount']['min'], raise_value)
            # if win_prob < 0.9:
            #     raise_value = min(raise_value, )
            # raise_value = min(raise_value)
            # if win_prob < 0.4:
            #     return 'fold', 0
            if self.hided_opponent == True and win_prob < 0.45: # and post_semi_win == True:  #### post_semi_win == True  <why ?>
                if post_semi_win == False:
                    return self.modified_fold(call_amount)
            if win_prob >= 0.8:
                # if pressure_ratio <= 0.50:
                my_stack = next((seat['stack'] for seat in round_state['seats'] if seat['uuid'] == uuid), None)
                if self.tell_always_fold(round_state, self.uuid, round_end = False, simulate_stack = my_stack + pot) == False:  # 不夠讓自己贏才進行raise
                    if self.street == 'flop' or self.street == 'turn':
                        raise_value = raise_action['amount']['min']
                    self.in_pot = raise_value
                    return 'raise', raise_value
                else:
                    self.in_pot = call_amount
                    return 'call', call_amount
            
            # random bluff to eliminate the emergency situation
            
            thresholds = [
                (0.50, 0.60),
                (0.25, 0.50)
            ]
            fold_thres = 0.2 # for win_prob
            if self.street == 'turn':
                thresholds = [
                    (0.50, 0.75),
                    (0.25, 0.60)
                ]
                fold_thres = 0.5 # for win_prob
            if self.street == 'river':
                thresholds = [
                    (0.50, 0.85),
                    (0.25, 0.70)
                ]
                fold_thres = 0.65 # for win_prob
                
            for pr_thresh, wp_thresh in thresholds:
                if post_semi_win == True:
                    print("~~~~~~~~~~~~may lose~~~~~~~~~~~~:(======:(")
                    break
                if (pressure_ratio >= pr_thresh or (post_semi_win == False and self.semi_win_exists == True)) and win_prob < wp_thresh:
                    return self.modified_fold(call_amount)
                if win_prob < fold_thres:
                    return self.modified_fold(call_amount)
            if post_semi_win == True and random.random() < 0.5:
                raise_value = raise_action['amount']['min']
                self.in_pot = raise_value
                return 'raise', raise_value
            self.in_pot = call_amount
            return 'call', call_amount
        
        #############################################
        # else:
        #     if self.street == 'preflop':
        #         # print(f"===================preflop=======================")
        #         if pressure_ratio > 1.5 and hand_strength < 6:
        #             return 'fold', 0

        #         if hand_strength >= 5:
        #             amount = raise_action['amount']
        #             return 'raise', amount['min']
        #         else:
        #             return 'call', call_amount
                
        #     else:
        #         # print("==============fffflop==========================")
        #         eval_rank = evaluate_hand(hole_card, community_card)
        #         win_prob = simulate_game(hole_card, community_card, round_state)  # prob of win
        #         if win_prob < 0.4:
        #             return 'fold', 0
        #         if win_prob >= 0.8:
        #             if pressure_ratio <= 0.3 and random.random() < blur_bluff:
        #                 return 'raise', raise_value
        #             else:
        #                 return 'call', call_amount
        #         # thresholds = [
        #         #     (0.50, 0.60),
        #         #     # (0.40, 0.56),
        #         #     # (0.30, 0.52),
        #         #     (0.25, 0.50)
        #         # ]
        #         thresholds = [
        #             (0.8, 0.6),
        #             (0.5, 0.5)
        #         ]
        #         for pr_thresh, wp_thresh in thresholds:
        #             if pressure_ratio >= pr_thresh and win_prob < wp_thresh:
        #                 return 'fold', 0
        #         return 'call', call_amount

    def modified_fold(self, call_amount):
        if self.in_pot == call_amount:
            return 'call', call_amount
        return 'fold', 0
        
    def bluff_safety_test(self, win_rate, faked_win_prob, safety_bluff_win_prob):  # safe: True / unsafe: False
        if self.lose_now:
            return False
        if win_rate <= safety_bluff_win_prob[self.street] or win_rate >= faked_win_prob[self.street]:
            return False
        # if self.oppo_fold_rate < 0.15:
        #     return False
        return True

    def min_mywin_raise_amount(self, round_state, call_amount, min_raise_amount, max_raise_amount, current_pot, own_stack):  # only used if raised
        raise_value = min_raise_amount
        while True:
            if raise_value > max_raise_amount:
                return -1  # no value
            can_win = self.tell_always_fold(round_state, self.uuid, round_end = False, simulate_stack = own_stack + current_pot + raise_value - call_amount)
            if can_win:
                return raise_value
            raise_value += 1
            
    def min_oppowin_raise_amount(self, round_state, call_amount, min_raise_amount, max_raise_amount, current_pot):  # only used if raised
        raise_value = min_raise_amount
        oppo_stack = -1
        for seat in round_state['seats']:
            if seat['uuid'] != self.uuid:
                oppo_stack = max(oppo_stack, seat['stack'])
        # print("~~~~~~!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!|||||||||||")
        while True:
            if raise_value > max_raise_amount:
                return -1  # no value
            can_win = self.tell_always_fold(round_state, self.uuid, round_end = False, simulate_stack = oppo_stack + current_pot + raise_value - call_amount)
            if can_win:
                return raise_value
            raise_value += 1

    def receive_game_start_message(self, game_info):
        self.can_always_fold = False
        self.bluff_dict = {}
        self.raise_rate_dict = {}
        # self.fold_times = {}  # {uuid : times, ...}
        for seat in game_info['seats']:
            player_uuid = seat['uuid']
            self.bluff_dict[player_uuid] = {
                'preflop': 0,
                'flop': 0,
                'turn': 0,
                'river': 0
            }
            self.raise_rate_dict[player_uuid] = {
                'preflop': 0,
                'flop': 0,
                'turn': 0,
                'river': 0
            }
        self.total_rounds = game_info['rule']['max_round']
        self.small_blind_amount = game_info['rule']['small_blind_amount']
        self.lose_now = False

    def receive_round_start_message(self, round_count, hole_card, seats):
        self.round_count = round_count
        self.hole_card = hole_card
        self.my_seat_idx = next((idx for idx, seat in enumerate(seats) if seat['uuid'] == self.uuid), None)
        self.previous_stage_pot = 0  # self's sum(round_state['pot']['main']['amount']) before current street
        self.in_pot = 0
        self.lets_bluff = False

    def receive_street_start_message(self, street, round_state):
        self.street = street
        self.community_card = round_state['community_card']
        self.small_blind_idx = round_state['small_blind_pos']
        self.big_blind_idx = round_state['big_blind_pos']
        self.action_histories = round_state['action_histories']
        self.previous_stage_pot += self.in_pot
        if street == 'preflop':
            self.my_lose_quota = self.get_my_lose_quota(round_state)
            if self.small_blind_idx == self.my_seat_idx:
                self.in_pot = round_state['small_blind_amount']
            elif self.big_blind_idx == self.my_seat_idx:
                self.in_pot = round_state['small_blind_amount'] * 2
            else:
                self.in_pot = 0
        else:
            self.in_pot = 0

    def receive_game_update_message(self, action, round_state):   # action: {'player_uuid': 'xheyustiqcwzjvnojeenqd', 'action': 'fold', 'amount': 0}
        self.community_card = round_state['community_card']
        self.small_blind_idx = round_state['small_blind_pos']
        self.big_blind_idx = round_state['big_blind_pos']
        self.action_histories = round_state['action_histories']
        
    def receive_round_result_message(self, winners, hand_info, round_state):
        history = round_state['action_histories']
        # self.update_bluff_dict(self, history)
        self.update_bluff_factor_dict(round_state, history, hand_info)
        self.can_always_fold = self.tell_always_fold(round_state, self.uuid)
        # self.lose_now maintain
        if len(round_state['seats']) == 2:
            opponent_uuid = -1
            for member in round_state['seats']:
                if self.uuid != member['uuid']:
                    opponent_uuid = member['uuid']
            self.lose_now = self.tell_always_fold(round_state, opponent_uuid)  # opponent win test
        # pass
        
    # def update_bluff_dict(self, history):  # {'uuid1': {'preflop': 2, 'flop': 1, 'turn': 0, 'river': 1}, ...}
    #     bluff_dict = {}
    #     for street in ['preflop', 'flop', 'turn', 'river']:
    #         actions = history.get(street, [])
    #         for act in actions:
    #             if act['action'] == 'RAISE':
    #                 pid = act['uuid']
    #                 if pid not in bluff_dict:
    #                     bluff_dict[pid] = {'preflop': 0, 'flop': 0, 'turn': 0, 'river': 0}
    #                 bluff_dict[pid][street] += 1

    #     return bluff_dict
    
    def update_bluff_factor_dict(self, round_state, history, hand_info, ratio = 0.7, raise_rate_update_ratio = 0.5):  # add raise_ratio_dict / add bluff_dict
        """
        計算每個玩家在每個 street 的 bluff factor。

        bluff factor = bluff raises / total raises
        bluff = 最後攤牌時手牌強度低於 BLUFF_THRESHOLD
        """
        from collections import defaultdict
        total_responses = defaultdict(lambda: {'preflop': 0, 'flop': 0, 'turn': 0, 'river': 0})
        total_raises = defaultdict(lambda: {'preflop': 0, 'flop': 0, 'turn': 0, 'river': 0})
        bluff_raises = defaultdict(lambda: {'preflop': 0, 'flop': 0, 'turn': 0, 'river': 0})

        # Step 1: 建立合法玩家列表（未棄牌 + 有座位）
        active_players = set()
        
        # print(f"======={type(round_state)}=======")
        
        for seat in round_state.get('seats', []):
            uuid = seat.get('uuid')
            state = seat.get('state')
            if uuid and state != 'folded':
                active_players.add(uuid)

        # Step 2: 分析每個 street 的 raise 行為
        for street in ['preflop', 'flop', 'turn', 'river']:
            actions = history.get(street, [])
            for act in actions:
                pid = act['uuid']
                total_responses[pid][street] += 1
                if act['action'] == 'RAISE':
                    total_raises[pid][street] += 1

                    # 玩家有 showdown，且未棄牌，才能判定 bluff
                    reversed_map = {2: '2', 3: '3', 4: '4', 5: '5', 6: '6',
                        7: '7', 8: '8', 9: '9', 10: 'T',
                        11: 'J', 12: 'Q', 13: 'K', 14: 'A'}
                    s1, s2 = 'S', 'D'
                    r1, r2 = 2, 4
                    for player in hand_info:
                        if player['uuid'] == pid:
                            r1, r2 = player['hand']['hole']['high'], player['hand']['hole']['low']
                            # print(f"=====================r1={r1}  r2={r2}================")
                            break
                    v1, v2 = r1, r2
                    if r1 == 1:
                        v1 = 14
                    if r2 == 1:
                        v2 = 14
                    is_pair = (r1 == r2)
                    is_suited = (s1 == s2)
                    high_card = max(v1, v2)
                    low_card = min(v1, v2)
                    if pid in active_players:
                        hand_strength = 0
                        if is_pair:
                            hand_strength += 3
                        if is_suited:
                            hand_strength += 1
                        if high_card >= 11:
                            hand_strength += 2
                        elif high_card >= 8:
                            hand_strength += 1
                        if high_card - low_card == 1:
                            hand_strength += 1
                        # print(f"hand_strength == {hand_strength}=================evaluate_hand")
                        # print(f"------------------------------------{r1}--------{r2}------------------------------------------")
                        # print(f"++++++++++++++++{(s1+reversed_map[r1], s2+reversed_map[r2])}+++++++++++++++++++++++++++++++++++++++++")
                        if (street == 'preflop' and hand_strength <= 3) or (street != 'preflop' and evaluate_hand([s1+reversed_map[r1], s2+reversed_map[r2]], round_state['community_card']) > 6):
                            # print(f"=========================here=============================")
                            bluff_raises[pid][street] += 1

        # Step 3: 計算 bluff factor（每個人每個 street）
        bluff_factor_dict = {}
        for pid in total_raises:
            bluff_factor_dict[pid] = {}
            for street in ['preflop', 'flop', 'turn', 'river']:
                total = total_raises[pid][street]
                bluffs = bluff_raises[pid][street]
                responses = total_responses[pid][street]
                now_bluff_factor = bluffs / total if total > 0 else 0.0
                now_raise_ratio = total / responses if responses > 0 else 0.0
                self.bluff_dict[pid][street] = now_bluff_factor * ratio + self.bluff_dict[pid][street] * (1 - ratio)
                self.raise_rate_dict[pid][street] = now_raise_ratio * raise_rate_update_ratio + self.raise_rate_dict[pid][street] * (1 - raise_rate_update_ratio)
                if round_state['round_count'] == 1:
                    self.bluff_dict[pid][street] = now_bluff_factor
                    self.raise_rate_dict[pid][street] = now_raise_ratio
        # {pid1:{'preflop':..., 'flop':..., ...}, pid2:{}}
    
    def check_winner_existence(self, round_state, diff):  # {uuid : True(win)/False, ...}
        exists = False
        self.semi_win = {}
        for player in round_state['seats']:
            uuid = player['uuid']
            stack = player['stack']
            if uuid != self.uuid:
                stack += diff
            state = player['state']
            self.semi_win[uuid] = False
            if state == 'participating':
                stack += round_state['pot']['main']['amount']
                # print(f"\n&&&&&&&&&&&&&& previous stage pot &&&&&&&&& {self.previous_stage_pot} &&&\n***\n&&&round_state['pot']['main']['amount']&&&&& {round_state['pot']['main']['amount']} &&&\n")
                self.semi_win[uuid] = self.tell_always_fold(round_state, uuid, round_end = False, simulate_stack = stack)
                if self.semi_win[uuid] and uuid != self.uuid:
                    exists = True
        return exists
    
    def tell_always_fold(self, round_state, uuid, round_end = True, simulate_stack = 0):
        my_stack = next((seat['stack'] for seat in round_state['seats'] if seat['uuid'] == uuid), None)
        if round_end == False:
            my_stack = simulate_stack
        num_player = len(round_state['seats'])
        half_total_stack = 1000 * num_player / 2
        nxt_small_blind_pos = round_state['small_blind_pos']
        while True:
            nxt_small_blind_pos = (nxt_small_blind_pos + 1) % num_player
            if round_state['seats'][nxt_small_blind_pos]['stack'] > 0:
                break
        nxt_big_blind_pos = round_state['big_blind_pos']
        while True:
            nxt_big_blind_pos = (nxt_big_blind_pos + 1) % num_player
            if round_state['seats'][nxt_big_blind_pos]['stack'] > 0:
                break
        my_seat_idx = next((idx for idx, seat in enumerate(round_state['seats']) if seat['uuid'] == uuid), None)       
        remain_rounds = self.total_rounds - self.round_count
        big_blind_cnt = 0
        small_blind_cnt = 0
        if my_seat_idx == nxt_small_blind_pos:
            big_blind_cnt = remain_rounds // 2
            small_blind_cnt = remain_rounds - big_blind_cnt
        elif my_seat_idx == nxt_big_blind_pos:
            small_blind_cnt = remain_rounds // 2
            big_blind_cnt = remain_rounds - small_blind_cnt
        else:
            big_blind_cnt = (remain_rounds - 1) // 2
            small_blind_cnt = remain_rounds - 1 - big_blind_cnt
        cost = (big_blind_cnt * 2 + small_blind_cnt) * round_state['small_blind_amount']
        if my_stack - cost > half_total_stack:
            return True
        return False     
    
    def get_my_lose_quota(self, round_state):  # diff(stack value) to lose state  [money the strongest opponent needs]  ## only used as round's end
        max_stack = -1
        opponent_uuid = -1
        for player in round_state['seats']:
            uuid = player['uuid']
            stack = player['stack']
            if uuid != self.uuid and max_stack < stack:
                max_stack = stack
        diff_to_win = 0  # money the strongest opponent needs for his win
        while True:
            lose_test = self.tell_always_fold(round_state, opponent_uuid, round_end=False, simulate_stack=max_stack + diff_to_win)
            if lose_test:
                return diff_to_win
            diff_to_win += 1

def setup_ai():
    return CallPlayer()

def evaluate_hand(hand, community):
    all_cards = hand + community
    ranks = '23456789TJQKA'
    suits = {'D': [], 'C': [], 'H': [], 'S': []}
    rank_counts = {rank: 0 for rank in ranks}

    for card in all_cards:
        rank, suit = card[1], card[0]
        suits[suit].append(rank)
        rank_counts[rank] += 1

    def is_straight_flush():
        for suit, cards in suits.items():
            if len(cards) >= 5:
                sorted_cards = sorted(set(cards), key=lambda x: ranks.index(x))
                for i in range(len(sorted_cards) - 4):
                    seq = sorted_cards[i:i+5]
                    if all(ranks.index(seq[j+1]) - ranks.index(seq[j]) == 1 for j in range(4)):
                        return True
        return False

    def is_four_of_a_kind():
        return 4 in rank_counts.values()

    def is_full_house():
        return 3 in rank_counts.values() and 2 in rank_counts.values()

    def is_flush():
        return any(len(cards) >= 5 for cards in suits.values())

    def is_straight():
        unique_ranks = sorted(set(rank_counts.keys()), key=lambda x: ranks.index(x))
        indices = [ranks.index(r) for r in unique_ranks if rank_counts[r] > 0]
        for i in range(len(indices) - 4):
            if indices[i+4] - indices[i] == 4:
                return True
        return False

    def is_three_of_a_kind():
        return 3 in rank_counts.values()

    def is_two_pair():
        return list(rank_counts.values()).count(2) >= 2

    def is_one_pair():
        return 2 in rank_counts.values()

    if is_straight_flush():
        return 1
    elif is_four_of_a_kind():
        return 2
    elif is_full_house():
        return 3
    elif is_flush():
        return 4
    elif is_straight():
        return 5
    elif is_three_of_a_kind():
        return 6
    elif is_two_pair():
        return 7
    elif is_one_pair():
        return 8
    else:
        return 9

def simulate_game(hole_card, community_card, round_state, n_simulations=500):
    def simulate_once(hole_card, community_card, opp_hole, remaining_cards):
        sim_community = copy.deepcopy(community_card)
        while len(sim_community) < 5:
            sim_community.append(remaining_cards.pop())

        my_rank = strength_compare(hole_card, opp_hole, sim_community)
        if my_rank == -1:
            return 0
        return 1  # not lose
        # my_rank  # 1(win), 0(tie), -1(lose)

    full_deck = generate_full_deck()
    used_cards = set(hole_card + community_card)
    remaining_cards_master = [c for c in full_deck if c not in used_cards]
    pot = round_state['pot']['main']['amount']
    wins = 0
    for _ in range(n_simulations):
        remaining_cards = remaining_cards_master[:]
        random.shuffle(remaining_cards)
        opp_hole = [remaining_cards.pop(), remaining_cards.pop()]
        wins += simulate_once(hole_card, community_card, opp_hole, remaining_cards)
    return wins / n_simulations

def generate_full_deck():
    suits = 'CDHS'
    ranks = '23456789TJQKA'
    return [s + r for s in suits for r in ranks]

import itertools

def strength_compare(hole1, hole2, community):
    def get_best_hand(cards):
        best_rank = 10  # worse than high card
        best_kickers = []

        for combo in itertools.combinations(cards, 5):
            rank = evaluate_hand(combo[:2], combo[2:])  # simulate hole + community
            if rank < best_rank:
                best_rank = rank
                best_kickers = get_kickers(combo)
            elif rank == best_rank:
                kickers = get_kickers(combo)
                if kickers > best_kickers:
                    best_kickers = kickers
        return best_rank, best_kickers

    def get_kickers(cards):
        """ Return sorted list of rank indices (high to low) as kickers """
        ranks_order = '23456789TJQKA'
        counts = {}
        for c in cards:
            r = c[1]
            counts[r] = counts.get(r, 0) + 1
        # Sort by (count, rank index descending)
        sorted_ranks = sorted(counts.items(), key=lambda x: (x[1], ranks_order.index(x[0])), reverse=True)
        return [ranks_order.index(rank) for rank, _ in sorted_ranks]

    all_cards1 = hole1 + community
    all_cards2 = hole2 + community

    rank1, kickers1 = get_best_hand(all_cards1)
    rank2, kickers2 = get_best_hand(all_cards2)

    if rank1 < rank2:
        return 1
    elif rank1 > rank2:
        return -1
    else:
        # Tie-breaker with kicker
        for k1, k2 in zip(kickers1, kickers2):
            if k1 > k2:
                return 1
            elif k1 < k2:
                return -1
        return 0  # Full tie
    
    
def get_total_pot_amount(round_state):
    """
    計算 main pot 和所有 side pot 的總金額
    
    Args:
        round_state (dict): 包含遊戲狀態的字典
    
    Returns:
        int: 所有 pot 的總金額
    """
    pot_info = round_state.get('pot', {})
    
    # 取得 main pot 金額
    main_pot_amount = pot_info.get('main', {}).get('amount', 0)
    
    # 取得所有 side pot 金額
    side_pots = pot_info.get('side', [])
    side_pot_total = sum(side_pot.get('amount', 0) for side_pot in side_pots)
    
    # 回傳總金額
    total_amount = main_pot_amount + side_pot_total
    
    return total_amount


# from itertools import combinations
# import copy

# def calculate_exact_win_rate(hole_card, community_card, round_state):
#     full_deck = generate_full_deck()
#     used = set(hole_card + community_card)
#     remaining = [c for c in full_deck if c not in used]

#     # 所有對手兩張牌的可能組合
#     opp_hole_candidates = list(combinations(remaining, 2))

#     # 需要補幾張公共牌（flop, turn, river）
#     needed = 5 - len(community_card)
#     win, tie, total = 0, 0, 0

#     for opp_hole in opp_hole_candidates:
#         new_remaining = [c for c in remaining if c not in opp_hole]
#         # 所有可能補牌的組合（如果已經 river，則只補空集合）
#         for extra_cards in combinations(new_remaining, needed):
#             full_community = community_card + list(extra_cards)

#             result = strength_compare(hole_card, list(opp_hole), full_community)
#             total += 1
#             if result == 1:
#                 win += 1
#             elif result == 0:
#                 tie += 1

#     return (win + tie * 0.5) / total if total > 0 else 0.0



# def tell_always_fold(self, round_state):
#         my_stack = next((seat['stack'] for seat in round_state['seats'] if seat['uuid'] == self.uuid), None)
#         num_player = len(round_state['seats'])
#         half_total_stack = 1000 * num_player / 2
#         nxt_small_blind_pos = round_state['small_blind_pos']
#         while True:
#             nxt_small_blind_pos = (nxt_small_blind_pos + 1) % num_player
#             if round_state['seats'][nxt_small_blind_pos]['stack'] > 0:
#                 break
#         nxt_big_blind_pos = round_state['big_blind_pos']
#         while True:
#             nxt_big_blind_pos = (nxt_big_blind_pos + 1) % num_player
#             if round_state['seats'][nxt_big_blind_pos]['stack'] > 0:
#                 break
#         my_seat_idx = next((idx for idx, seat in enumerate(round_state['seats']) if seat['uuid'] == self.uuid), None)       
#         remain_rounds = self.total_rounds - self.round_count
#         big_blind_cnt = 0
#         small_blind_cnt = 0
#         if my_seat_idx == nxt_small_blind_pos:
#             big_blind_cnt = remain_rounds // 2
#             small_blind_cnt = remain_rounds - big_blind_cnt
#         elif my_seat_idx == nxt_big_blind_pos:
#             small_blind_cnt = remain_rounds // 2
#             big_blind_cnt = remain_rounds - small_blind_cnt
#         else:
#             big_blind_cnt = (remain_rounds - 1) // 2
#             small_blind_cnt = remain_rounds - 1 - big_blind_cnt
#         cost = (big_blind_cnt * 2 + small_blind_cnt) * round_state['small_blind_amount']
#         if my_stack - cost > half_total_stack:
#             self.can_always_fold = True




# if self.my_lose_quota < -1: #< 50:  # round_cnt added  emergency cases v1 --bad
    #     print("~~-------------- Emergency Here --------------~~")  ### problem to fix
    #     press_thres1 = 0.3
    #     press_thres2 = 0.15
    #     thresholds = [
    #         (press_thres1, 0.60),
    #         (press_thres2, 0.50)
    #     ]
    #     fold_thres = 0.2
    #     if self.street == 'turn':
    #         thresholds = [
    #             (press_thres1, 0.75),
    #             (press_thres2, 0.60)
    #         ]
    #         fold_thres = 0.5
    #     if self.street == 'river':
    #         thresholds = [
    #             (press_thres1, 0.85),
    #             (press_thres2, 0.70)
    #         ]
    #         fold_thres = 0.65   
    #     for pr_thresh, wp_thresh in thresholds:
    #         if post_semi_win == True:
    #             print("~~~~~~~~~~~~may lose~~~~~~~~~~~~:(======:(")
    #             break
    #         if (pressure_ratio >= pr_thresh or (post_semi_win == False and self.semi_win_exists == True)) and win_prob < wp_thresh:
    #             return 'fold', 0
    #         if win_prob < fold_thres:
    #             return 'fold', 0 
    # else: ############################################# general cases