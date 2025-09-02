### Beginner project building a deck of cards and the card game "War". 
### Used to help understand the basics of OOP, game logic, functions, and errors/exceptions handling.

from dataclasses import dataclass # For creating data classes

@dataclass # Data class for a playing card
class Card: # Represents a playing card with rank and suit
    rank: str # Rank of the card (e.g., '2', '3', ..., '10', 'J', 'Q', 'K', 'A')
    suit: str # Suit of the card (e.g., 'H', 'D', 'C', 'S')

    def __str__(self): 
        return f"{self.rank}{self.suit}" # String representation of the card

import random # For shuffling the deck
from typing import List # For type hinting

ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']  # Standard card ranks
suits = ['H', 'D', 'C', 'S']  # Hearts, Diamonds, Clubs, Spades

class Deck: # Represents a standard deck of 52 playing cards
    def __init__(self): # Initialize a new deck of cards
        self._cards: List[Card] = [Card(rank, suit) for suit in suits for rank in ranks] # Create a standard 52-card deck
    
    def shuffle(self) -> None: # Shuffle the deck of cards
        random.shuffle(self._cards) # Shuffle the deck

    def deal(self, num_cards: int) -> List[Card]: # Deal num_cards from the top of the deck
        if num_cards > len(self._cards):  
            raise ValueError(f"Need {num_cards} cards, but only {len(self._cards)} left in the deck")  # Check if enough cards are available

        hand = self._cards[:num_cards]  # Get the top num_cards from the deck
        del self._cards[:num_cards] # Remove dealt cards from the deck
        return hand
    
    def peek(self, num_cards: int) -> List[Card]: # Peek at the top num_cards without removing them
        if num_cards > len(self._cards):  
            raise ValueError(f"Need {num_cards} cards, but only {len(self._cards)} left in the deck")  # Check if enough cards are available
        return self._cards[:num_cards]  # Return the top num_cards without removing them
    
    def __len__(self) -> int: # Get the number of cards left in the deck
        return len(self._cards)

RANK_VALUE = {rank: index for index, rank in enumerate(ranks, start=2)} # Map ranks to their values for comparison

def card_value(card: Card) -> int: # Get the value of a card based on its rank
    return RANK_VALUE[card.rank] # Return the value of the card's rank

from collections import deque # For creating a deque
from typing import Deque # For type hinting

# War Game Implementation
class WarGame: # Class to simulate the War card game
    def __init__(self, verbose: bool = False): # Initialize the game with two players and a deck
        self.verbose = verbose # Verbosity flag for detailed output
        deck = Deck() # Create a new deck
        deck.shuffle() # Shuffle the deck
        self.player1: deque[Card] = deque(deck.deal(26)) # Deal 26 cards to player 1
        self.player2: deque[Card] = deque(deck.deal(26)) # Deal 26 cards to player 2
    
    def _log(self, message: str) -> None:   # Log messages if verbosity is enabled
        if self.verbose:
            print(message)
    
    def _collect_spoils(self, winner: Deque[Card], spoils: List[Card]) -> None: # Collect spoils of war for the winner
        random.shuffle(spoils) # Shuffle the spoils before adding to the winner's deck
        winner.extend(spoils) # Add spoils to the winner's deck

    def _draw_one(self) -> tuple[Card | None, Card | None, list[Card]]: # Draw one card from each player's deck and return them
        if not self.player1 or not self.player2: # Check if either player has run out of cards
            return None, None, [] # Return None if the game is over
        card1 = self.player1.popleft() # Draw a card from player 1
        card2 = self.player2.popleft() # Draw a card from player 2
        spoils = [card1, card2] # Initialize spoils with the drawn cards
        self._log(f"Player 1 plays {card1}, Player 2 plays {card2}") # Log the drawn cards
        return card1, card2, spoils # Return the drawn cards and spoils
    
    def _draw_war_packet(self, pile: Deque[Card]) -> tuple[list[Card], Card | None]: # Draw a war packet from a player's deck
        down = []   # Cards placed face down
        face_down_count = min(3, max(0,len(pile) - 1)) # Determine how many cards can be placed face down
        for _ in range(face_down_count): 
            down.append(pile.popleft()) # Draw face-down cards
        
        up = pile.popleft() if pile else None   # Draw the face-up card
        return down, up # Return the face-down cards and the face-up card
    
    def _resolve_war(self, spoils: List[Card]) -> str: # Resolve a war situation
        self._log("War!") # Log the war event
        war_down1, war_up1 = self._draw_war_packet(self.player1) # Player 1 draws war packet
        war_down2, war_up2 = self._draw_war_packet(self.player2) # Player 2 draws war packet
        spoils.extend(war_down1 + war_down2) # Add face-down cards to spoils
        if war_up1: spoils.append(war_up1) # Add player 1's face-up card to spoils
        if war_up2: spoils.append(war_up2) # Add player 2's face-up card to spoils
        self._log(f"Player 1 puts down {len(war_down1)} cards and plays {war_up1}") # Log player 1's war packet
        self._log(f"Player 2 puts down {len(war_down2)} cards and plays {war_up2}") # Log player 2's war packet

        if war_up1 is None: # Player 1 cannot continue the war
            self._log("Player 1 cannot continue the war and loses!") # Log player
            return "Player 2"
        if war_up2 is None: # Player 2 cannot continue the war
            self._log("Player 2 cannot continue the war and loses!") # Log player 2's loss
            return "Player 1"   
        if war_up1 is None and war_up2 is None:
            self._log("Both players cannot continue the war. It's a draw!")
            return "Draw" 
        
        v1, v2 = card_value(war_up1), card_value(war_up2) # Get the values of the face-up cards
        if v1 > v2: # Player 1 wins the war
            self._log("Player 1 wins the war")  # Log player 1's win
            return "Player 1"
        elif v2 > v1: # Player 2 wins the war
            self._log("Player 2 wins the war")  # Log player 2's win
            return "Player 2"
        else: # Another war situation
            return self._resolve_war(spoils) # Recursively resolve the war
    
    def play_round(self) -> str | None:
        card1, card2, spoils = self._draw_one()
        if card1 is None or card2 is None: # Check if the game is over
            return "Game Over"
        
        v1, v2 = card_value(card1), card_value(card2) # Get the values of the drawn cards
        if v1 > v2: # Player 1 wins the round
            self._log("Player 1 wins the round") # Log player 1's win
            self._collect_spoils(self.player1, spoils)  # Collect spoils for player 1
            return "Player 1"
        elif v2 > v1: # Player 2 wins the round
            self._log("Player 2 wins the round") # Log player 2's win
            self._collect_spoils(self.player2, spoils)  # Collect spoils for player 2
            return "Player 2"
        else: # War situation
            winner = self._resolve_war(spoils) # Resolve the war
            if winner == "Player 1":
                self._collect_spoils(self.player1, spoils)  # Collect spoils for player 1
                return "Player 1"
            elif winner == "Player 2":   
                self._collect_spoils(self.player2, spoils)  # Collect spoils for player 2
                return "Player 2"
            else:
                if len(self.player1) > len(self.player2):
                    self._collect_spoils(self.player1, spoils)
                    return "Player 1"
                elif len(self.player2) > len(self.player1):
                    self._collect_spoils(self.player2, spoils)
                    return "Player 2"
                else:
                    return "Draw"
    def play_game(self, max_rounds: int = 1000) -> tuple[str, int]: # Play the game until one player wins
        round_num = 0 # Initialize round counter
        while self.player1 and self.player2 and round_num < max_rounds: # Continue until one player runs out of cards or max rounds reached
            round_num += 1 # Increment round counter
            if self.verbose and round_num % 50 == 1:
                self._log(f"--- Round {round_num} | P1: {len(self.player1)} cards | P2: {len(self.player2)} cards ---") # Log the round number every 10 rounds and cards left for each player
            self.play_round() # Play a round
        if not self.player1 and not self.player2:
            return "Draw", round_num
        elif not self.player1:
            return "Player 2", round_num
        elif not self.player2:
            return "Player 1", round_num
        else:
            if len(self.player1) > len(self.player2):
                return "Player 1", round_num
            elif len(self.player2) > len(self.player1):
                return "Player 2", round_num
            else:
                return "Draw", round_num

if __name__ == "__main__":
    game = WarGame(verbose=True)   # set to False for a quiet, faster run
    winner, rounds = game.play_game(max_rounds=1000)
    print("\n========================")
    print(f"Result: {winner}")
    print(f"Rounds played: {rounds}")
    print(f"Player 1 cards left: {len(game.player1)}")
    print(f"Player 2 cards left: {len(game.player2)}")
