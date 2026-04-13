from scripts.cards import cards
import random
import time
import math

def create_entity(): # The function creates a player or dealer
    return {
        "hand": [],
        "names": [],
        "values": [],
        "keys": [],
        "total": 0
    }


def get_card(entity, deck, entity2):
    if len(deck)==0:
        new_deck = list(cards.keys()) * 3
        for i in (entity["keys"] + entity2["keys"]):
            new_deck.remove(i)
        deck[:] = new_deck

    key = deck[random.randint(0, len(deck) - 1)] # Randomly select a card from the deck, saves the index, and removes the card from the deck

    entity["hand"].append(cards[key]["card"])
    entity["names"].append(cards[key]["name"])
    entity["values"].append(cards[key]["value"])
    entity["keys"].append(key)

    deck.remove(key)
    calculate_total(entity) # Calculates the total value of the player cards


def calculate_total(entity): # The function calculates the total value of the player's cards
    total=0
    aces=0

    for v in entity["values"]:
        if v==11: # If the card is an ace, save it for later, else add the card value to the total
            aces+=1
        else:
            total+=v

    total_with_aces=total
    for i in range(aces): # For each ace, add 11 to the total if possible, else add 1
        if total_with_aces>10:
            total_with_aces+=1
        else:
            total_with_aces+=11

        if total_with_aces>21: # If the total is greater than 21 (f.e. if you have a 10, and 2 aces, you first get 11 -> now you have 21, and the second ace adds 1 -> 22)...
            total_with_aces=total
            for i in range(aces):
                total_with_aces+=1

    entity["total"]=total_with_aces


def print_cards(player, dealer, turn="first"):
    if turn == "first":
        print("\033[46;30mPlayer's hand:\033[0m\n")
        time.sleep(0.3)
        for i in range(len(player["hand"])):
            print(player["hand"][i] + "   |   " + player["names"][i])
            time.sleep(0.3)

        print("\nTotal: " + str(player["total"]) + "\n")

        print("\033[45;30mDealer's hand:\033[0m\n")
        time.sleep(0.3)
        for i in range(len(dealer["hand"])):
            if i==1:
                print("🂠   |   Hidden card")
            else:
                print(dealer["hand"][i] + "   |   " + dealer["names"][i])
            time.sleep(0.3)

        print("\nTotal: "+str(dealer["values"][0])+" + ¿?")

        time.sleep(0.3)

    elif turn == "player":
        print("\n\033[46;30mPlayer's hand:\033[0m\n")
        time.sleep(0.3)
        for i in range(len(player["hand"])):
            print(player["hand"][i] + "   |   " + player["names"][i])
            time.sleep(0.3)

        print("\nTotal: " + str(player["total"]) + "\n")

    elif turn == "dealer":
        print("\n\033[45;30mDealer's hand:\033[0m")

        temp_dealer = create_entity() # Temporary entity to calculate the total value of the dealer's cards
        for i in range(len(dealer["hand"])):
            temp_dealer["values"].append(dealer["values"][i])
            calculate_total(temp_dealer)
            print(dealer["hand"][i] + "   |   " + dealer["names"][i]+"   |   Total: "+str(temp_dealer["total"]))
            time.sleep(0.5)

        print("\nTotal: " + str(dealer["total"]) + "\n")


def main():
    while True:
        try:
            money = int(input("\033[1;4mHow much money do you want to start with?\033[0m\n"))
            break
        except KeyboardInterrupt:
            exit()
        except:
            print("Please enter an integer")

    print("\n--------------------------------------------------------------")
    print("--------------------------------------------------------------")
    print("--------------------------------------------------------------\n")

    deck = list(cards.keys())

    while money > 0:
        player = create_entity()
        dealer = create_entity()

        print("\033[1;4mROUND STARTS:          You have $" + str(money) + "          " + str(len(deck)) + " cards left\033[m\n")

        bet = int(input("How much money do you want to bet?\n"))  # Betting amount
        while bet > money:
            bet = int(input("Not enough money. How much money do you want to bet?\n"))

        money -= bet # Take the bet from the player's money

        print("\nYou bet $" + str(bet) + "     -$"+str(bet)+"     You have $" + str(money)+" now. Good luck!\n")

        input("Press any key to start...")
        print("\n")

        #----- 1. FIRST CARDS -----

        get_card(entity=player, deck=deck, entity2=dealer) # The first two cards are dealt to the player and dealer
        get_card(entity=player, deck=deck, entity2=dealer)

        get_card(entity=dealer, deck=deck, entity2=player)
        get_card(entity=dealer, deck=deck, entity2=player)

        print_cards(player, dealer, turn="first") # Print the starting cards. The first turn shows both, player and dealer

        #----- 2. PLAYER TURN -----

        while player["total"] < 21: # While the player's total is less than 21, ask him to take decisions
            action = input("\nHit (h) or Stand (s)?\n")

            if action == "h": # If the player hits, get a new card and now only show the player's cards
                get_card(entity=player, deck=deck, entity2=dealer)
                print_cards(player, dealer, turn="player")
            else: # If the player stands, exit the loop
                break

        #----- 3. DEALER TURN -----

        if player["total"] < 22 and not (player["total"] == 21 and len(player["hand"]) == 2): # The first statement checks that you aren't busted. Second checks that you don't have a 2-card blackjack
            time.sleep(0.5)
            while dealer["total"] < 17: # Give cards to the dealer until he reaches 17
                get_card(entity=dealer, deck=deck, entity2=player)

        if player["total"] < 22:
            print_cards(player, dealer, turn="dealer") # Prints them. The dealer turn means that only dealer cards are shown

        #----- 4. COMPARE -----

        if player["total"] < 22:
            print("\033[46;30mPlayer: "+str(player["total"])+"\033[0m\n\033[45;30mDealer: "+str(dealer["total"])+"\033[0m\n")
            time.sleep(0.5)

        #----- 5. RESULT -----

        # First, checks that player nor dealer busted
        if player["total"] > 21: # If the player busted, you lose
            print("\033[31mYou went over 21! You lose! You don't get back the $" + str(bet) + " betted!\033[0m")

        elif dealer["total"] > 21: # If the dealer busted, and you didn't (checked already), you win
            print("\033[32mDealer went over 21! You win! You get your bet ($" + str(bet) + ") x2:   You get $" + str(bet*2) + "\033[0m")
            money += bet*2

        # If neither busted, we check for natural blackjack
        elif player["total"] == 21 and dealer["total"]!=21 and len(player["hand"]) == 2: # If the player has a blackjack, dealer doesn't, and its a 2-card blackjack
            print("\033[93mYou got a natural blackjack! You get your bet ($" + str(bet) + ") x2.5:   You get $" + str(math.floor(bet*2.5)) + "\033[0m")
            money += math.floor(bet*2.5)

        elif player["total"] > dealer["total"]:
            print("\033[32mYou win! You get your bet ($" + str(bet) + ") x2:   You get $" + str(bet*2) + "\033[0m")
            money += bet*2

        elif player["total"] == dealer["total"]:
            print("\033[33mYou tie! You get your bet ($" + str(bet) + ") back:   You get $" + str(bet) + "\033[0m")
            money += bet

        elif player["total"] < dealer["total"]:
            print("\033[31mYou lose! you don't get back the $" + str(bet) + " betted!\033[0m")

        input("Press any key to start a new round...")
        print("\n")

    print("\033[91mYou lost all your money! Good luck next time!\033[0m")

main()