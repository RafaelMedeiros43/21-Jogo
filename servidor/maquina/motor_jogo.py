import random
import threading

class MotorJogo:
    def __init__(self):
        self.lock = threading.Lock()
        self.score = 0
        self.reset_round()

    def reset_round(self):
        self.deck = list(range(1, 12))
        random.shuffle(self.deck)
        
        self.hands = [[self.deck.pop(), self.deck.pop()], [self.deck.pop(), self.deck.pop()]]
        self.stands = [False, False]
        self.round_over = False
        self.current_turn = 0  # 0 para P1, 1 para P2. O Jogador 1 começa
        self.msg = "Nova ronda! Jogador 1 começa."

    def get_state_for_player(self, player_id):
        opp_id = 1 if player_id == 0 else 0
        with self.lock:
            opp_visible = [self.hands[opp_id][0]] 
            
            return {
                "score": self.score,
                "my_hand": self.hands[player_id],
                "opp_visible": opp_visible,
                "my_stand": self.stands[player_id],
                "opp_stand": self.stands[opp_id],
                "round_over": self.round_over,
                "is_my_turn": self.current_turn == player_id,  # Diz ao cliente se é a vez dele
                "msg": self.msg
            }

    def play_action(self, player_id, action):
        with self.lock:
            if self.round_over: return
            
            #Ignora a jogada se não for a vez dele
            if player_id != self.current_turn: 
                return 
            
            if action == "hit" and not self.stands[player_id]:
                if len(self.deck) > 0:
                    self.hands[player_id].append(self.deck.pop())
                    self.msg = f"Jogador {player_id+1} pediu carta."
            elif action == "stand":
                self.stands[player_id] = True
                self.msg = f"Jogador {player_id+1} deu stand."

            self.check_round_end()

            #PASSAGEM DE TURNO
            if not self.round_over:
                opp_id = 1 if player_id == 0 else 0
                # Só passa a vez se o adversário ainda não tiver dado stand
                if not self.stands[opp_id]:
                    self.current_turn = opp_id

    def check_round_end(self):
        if self.stands[0] and self.stands[1]:
            self.round_over = True
            score_p1 = sum(self.hands[0])
            score_p2 = sum(self.hands[1])
            
            p1_bust = score_p1 > 21
            p2_bust = score_p2 > 21

            if p1_bust and p2_bust:
                if score_p1 < score_p2: self.score += 1
                elif score_p2 < score_p1: self.score -= 1
            elif p1_bust:
                self.score -= 1
            elif p2_bust:
                self.score += 1
            else:
                if score_p1 > score_p2: self.score += 1
                elif score_p2 > score_p1: self.score -= 1
            
            self.msg = f"Ronda terminou! P1:{score_p1} | P2:{score_p2}. Score global: {self.score}"