def evaluate_state(player1, player2):
    """
    Evaluates the desirability of the current game state.

    Parameters:
        player1 (Player): The AI player.
        player2 (Player): The opponent.

    Returns:
        int: A score representing the desirability of the state.
    """
    score = opponent_score = 0
    
    house_length = [7,7,5,4,4,3,2]
    j=0
    for i in player1.get_cards().values() :
        score += len(i) /house_length[j]
        j+=1
    
    j=0
    for i in player2.get_cards().values() :
        opponent_score += len(i)/house_length[j]
        j+=1
    
    return score - opponent_score

def find_varys(cards):
    '''
    This function finds the location of Varys on the board.

    Parameters:
        cards (list): list of Card objects

    Returns:
        varys_location (int): location of Varys
    '''

    varys = [card for card in cards if card.get_name() == 'Varys']

    varys_location = varys[0].get_location()

    return varys_location

def get_valid_moves(cards):
    '''
    This function gets the possible moves for the player.

    Parameters:
        cards (list): list of Card objects

    Returns:
        moves (list): list of possible moves
    '''

    # Get the location of Varys
    varys_location = find_varys(cards)

    # Get the row and column of Varys
    varys_row, varys_col = varys_location // 6, varys_location % 6

    moves = []

    # Get the cards in the same row or column as Varys
    for card in cards:
        if card.get_name() == 'Varys':
            continue

        row, col = card.get_location() // 6, card.get_location() % 6

        if row == varys_row or col == varys_col:
            moves.append(card.get_location())

    return moves

def minimax(cards, player1, player2, maximizing_player, depth, alpha, beta):
    """
    Implements the Minimax algorithm with depth-limited search.

    Parameters:
        cards (list): List of Card objects representing the board state.
        player1 (Player): The AI player.
        player2 (Player): The opponent.
        depth (int): The current depth of the search.
        maximizing_player (bool): True if maximizing, False if minimizing.

    Returns:
        tuple: (best_score, best_move)
    """
    
    if depth == 0 or not get_valid_moves(cards):
        return evaluate_state(player1, player2), None

    if maximizing_player:
        max_score = float('-inf')
        best_move = None
        for move in get_valid_moves(cards):
            new_cards , new_player , selected_house = make_move(cards, move, player1)
            set_banners(new_player, player2, selected_house, 1)
            new_score, _ = minimax(new_cards, new_player, player2, False , depth-1, alpha, max(beta, max_score))
            if new_score > max_score:
                max_score = new_score
                best_move = move
                if max_score > alpha:
                    break
        return max_score, best_move
    else:
        min_score = float('inf')
        best_move = None
        for move in get_valid_moves(cards):
            new_cards , new_player , selected_house = make_move(cards, move, player2)
            set_banners(player1, new_player, selected_house, 2)
            new_score, _ = minimax(new_cards, player1, new_player, True , depth-1, min(min_score, alpha), beta)
            if new_score < min_score:
                min_score = new_score
                best_move = move
                if min_score < beta:
                    break
        return min_score, best_move

def find_card(cards, location):
    '''
    This function finds the card at the location.

    Parameters:
        cards (list): list of Card objects
        location (int): location of the card

    Returns:
        card (Card): card at the location
    '''

    for card in cards:
        if card.get_location() == location:
            return card

import copy
def make_move(cards, move, player):
    '''
    This function makes a move for the player.

    Parameters:
        cards (list): list of Card objects
        move (int): location of the card
        player (Player): player making the move
    '''
    
    copy_player = copy.deepcopy(player) # Assuming Player has a copy method
    copy_cards = copy.deepcopy(cards)  # Assuming Card has a copy method
    
    # Get the location of Varys
    varys_location = find_varys(copy_cards)

    # Find the row and column of Varys
    varys_row, varys_col = varys_location // 6, varys_location % 6

    # Get the row and column of the move
    move_row, move_col = move // 6, move % 6

    # Find the selected card
    selected_card = find_card(copy_cards, move)
    
    removing_cards = []

    # Find the cards that should be removed
    for i in range(len(copy_cards)):
        if copy_cards[i].get_name() == 'Varys':
            varys_index = i
            continue
        
        # If the card is between Varys and the selected card and has the same house as the selected card
        if varys_row == move_row and varys_col < move_col:
            if copy_cards[i].get_location() // 6 == varys_row and varys_col < copy_cards[i].get_location() % 6 < move_col and copy_cards[i].get_house() == selected_card.get_house():
                removing_cards.append(copy_cards[i])

                # Add the card to the player's cards
                copy_player.add_card(copy_cards[i])
        
        elif varys_row == move_row and varys_col > move_col:
            if copy_cards[i].get_location() // 6 == varys_row and move_col < copy_cards[i].get_location() % 6 < varys_col and copy_cards[i].get_house() == selected_card.get_house():
                removing_cards.append(copy_cards[i])

                # Add the card to the player's cards
                copy_player.add_card(copy_cards[i])
        
        elif varys_col == move_col and varys_row < move_row:
            if copy_cards[i].get_location() % 6 == varys_col and varys_row < copy_cards[i].get_location() // 6 < move_row and copy_cards[i].get_house() == selected_card.get_house():
                removing_cards.append(copy_cards[i])

                # Add the card to the player's cards
                copy_player.add_card(copy_cards[i])
        
        elif varys_col == move_col and varys_row > move_row:
            if copy_cards[i].get_location() % 6 == varys_col and move_row < copy_cards[i].get_location() // 6 < varys_row and copy_cards[i].get_house() == selected_card.get_house():
                removing_cards.append(copy_cards[i])

                # Add the card to the player's cards
                copy_player.add_card(copy_cards[i])

    # Set the location of Varys
    copy_cards[varys_index].set_location(move)
        
    # Remove the cards
    for card in removing_cards:
        copy_cards.remove(card)
    
    # Remove the selected card
    copy_cards.remove(selected_card)

    # Return the selected card's house
    return copy_cards , copy_player , selected_card.get_house()

def set_banners(player1, player2, last_house, last_turn):
    '''
    This function sets the banners for the players.

    Parameters:
        player1 (Player): player 1
        player2 (Player): player 2
        last_house (str): house of the last chosen card
        last_turn (int): last turn of the player

    Returns:
        player1_status (dict): status of the cards for player 1
        player2_status (dict): status of the cards for player 2
    '''

    # Get the cards of the players
    player1_cards = player1.get_cards()
    player2_cards = player2.get_cards()

    # Get the banners of the players
    player1_banners = player1.get_banners()
    player2_banners = player2.get_banners()

    # Initialize the status of the cards
    player1_status = {}
    player2_status = {}

    for house in player1_cards.keys():
        # Flag to keep track of the selected player
        selected_player = None

        # The player with the more cards of a house gets the banner
        if len(player1_cards[house]) > len(player2_cards[house]):
            # Give the banner to player 1
            selected_player = 1

        elif len(player2_cards[house]) > len(player1_cards[house]):
            # Give the banner to player 2
            selected_player = 2

        # If the number of cards is the same, the player who chose the last card of that house gets the banner
        else:
            if last_house == house:
                if last_turn == 1:
                    # Give the banner to player 1
                    selected_player = 1

                else:
                    # Give the banner to player 2
                    selected_player = 2

            else: # If the last card was not of the same house
                if player1_banners[house] > player2_banners[house]: # If player 1 has more banners of the house
                    selected_player = 1
                
                elif player2_banners[house] > player1_banners[house]: # If player 2 has more banners of the house
                    selected_player = 2

        # If player 1 should get the banner
        if selected_player == 1:
            # Give the banner to player 1
            player1.get_house_banner(house)
            player2.remove_house_banner(house)

            # Set the status of the cards
            if len(player1_cards[house]) != 0:
                player1_status[house] = len(player1_cards[house]), 'Green'

            else:
                player1_status[house] = len(player1_cards[house]), 'White'

            player2_status[house] = len(player2_cards[house]), 'White'

        elif selected_player == 2:
            # Give the banner to player 2
            player1.remove_house_banner(house)
            player2.get_house_banner(house)

            # Set the status of the cards
            if len(player2_cards[house]) != 0:
                player2_status[house] = len(player2_cards[house]), 'Green'

            else:
                player2_status[house] = len(player2_cards[house]), 'White'

            player1_status[house] = len(player1_cards[house]), 'White'

        else: # If no player has the banner
            player2_status[house] = len(player2_cards[house]), 'White'
            player1_status[house] = len(player1_cards[house]), 'White'

    return player1_status, player2_status

def get_move(cards, player1, player2):
    """
    Gets the best move for the AI using the Minimax algorithm.

    Parameters:
        cards (list): List of Card objects representing the board state.
        player1 (Player): The AI player.
        player2 (Player): The opponent.

    Returns:
        int: The best move index.
    """
    copy_player1 = copy.deepcopy(player1)
    copy_player2 = copy.deepcopy(player2)
    copy_cards = copy.deepcopy(cards)
    _, best_move = minimax(copy_cards, copy_player1, copy_player2, True , 4, float("inf"), float("-inf"))
    return best_move