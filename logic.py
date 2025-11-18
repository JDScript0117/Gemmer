import interact
from constants import *
from socket import socket
from random import randint, shuffle, choice, sample
from copy import deepcopy

def makeDict(val : list) -> dict:
	d = {}
	for i in val:
		d[str(i)] = str(i)
	return d

def sendMsg(server : socket, players : list[str], msg : str) -> None:
	for player in players:
		interact.sendMessage(server, player, msg)
	return

def sendCmd(server : socket, players : list[str], cmd : str = "cls") -> None:
	for player in players:
		interact.sendMessage(server, player, cmd)
	return

class Player:
	name : str
	identity : str
	occupations : list[str]
	usedOccuptions : list[str]
	cards : list[str]
	cardsLast : list[str]
	alive : bool
	def __init__(self, name : str, identity : str, occupations : list) -> None:
		self.name = name
		self.identity = identity
		self.occupations = occupations
		self.usedOccuptions = []
		self.cards = []
		self.cardsLast = []
		self.alive = True

class GameMode:
	name : str
	playerCnt : int
	banCnt : int
	identities : list[str]
	occupations : list[str]
	occupationCnt : dict[str, int]
	cardCnt : dict[str, int]
	playerCardCnt : dict[str, int]
	winDiff : dict[str, int]
	loseDiff : dict[str, int]
	def __init__(self, name : str) -> None:
		self.name = name
		self.playerCnt = deepcopy(DICT_OF_NUMBER_OF_PLAYERS[name])
		self.banCnt = deepcopy(DICT_OF_NUMBER_OF_BAN_OCCUPATIONS[name])
		self.identities = deepcopy(DICT_OF_IDENTITIES[name])
		self.occupations = deepcopy(DICT_OF_OCCUPATIONS[name])
		self.occupationCnt = deepcopy(DICT_OF_NUMBER_OF_INITIAL_OCCUPATIONS_EACH_IDENTITY[name])
		self.cardCnt = deepcopy(DICT_OF_NUMBER_OF_CARDS_EACH_TYPE[name])
		self.playerCardCnt = deepcopy(DICT_OF_NUMBER_OF_INITIAL_CARDS_EACH_IDENTITY[name])
		self.winDiff = deepcopy(RATING_DIFF_FOR_WINNER[name])
		self.loseDiff = deepcopy(RATING_DIFF_FOR_LOSER[name])
		return
	def prepare(self, players : list[Player]) -> None:
		return
	def end(self, players : list[Player]) -> None:
		return

class ClassicMode(GameMode):
	name : str
	playerCnt : int
	banCnt : int
	identities : list[str]
	occupations : list[str]
	occupationCnt : dict[str, int] 
	cardCnt : dict[str, int]
	playerCardCnt : dict[str, int]
	winDiff : dict[str, int]
	loseDiff : dict[str, int]
	def __init__(self) -> None:
		GameMode.__init__(self, "Classic")
	def prepare(self, server : socket, players : list[Player]) -> None:
		banned = sample(self.occupations, self.banCnt)
		for occupation in self.occupations:
			self.occupations.remove(occupation)
		for player in players:
			sendMsg(server, [player.name], f"The banned occupations are {banned}.")
		gemmer = Player
		survivor = Player
		for i in range(0, self.playerCnt):
			player = players[i]
			if player.identity == "Gemmer":
				gemmer = player
			if player.identity == "Survivor":
				survivor = player
		sendMsg(server, [gemmer.name], f"{survivor.name} is Survivor.")
		reply = interact.askQuestion(server, survivor.name, f"Which occupation do you want? Choose one from {self.occupations}.", "Invalid! Try again!", makeDict(self.occupations))
		survivor.identity = reply
		self.occupations.remove(reply)
		for player in players:
			if player.identity != "Survivor":
				sendMsg(server, [player.name], f"The survivor chose {reply} as his identity.")
			sendMsg(server, [player.name], f"The left occupations are {self.occupations}.")
		return
	def end(self, players : list[Player]) -> None:
		for player in players:
			if not player.identity in self.identities:
				player.identity = "Survivor"
		return

def getMode(mode : str) -> GameMode:
	if mode == "Classic":
		return ClassicMode()
	return ClassicMode()

class Game:
	server : socket
	mode : GameMode
	deck : list[str]
	pile : list[str]
	players : list[Player]
	names : list[str]
	getPlayer : dict[str, Player]
	getType : dict[str, str]
	def __init__(self, server : socket, modeName : str, names : list[str]) -> None:
		mode = getMode(modeName)
		assert(mode.playerCnt == len(names))
		self.server = server
		self.mode = deepcopy(mode)
		self.deck = []
		self.pile = []
		self.names = names
		self.getPlayer = {}
		self.getType = {}
		self.getType["F"] = "F"
		self.getType["G"] = "G"
		self.getType["W"] = self.getType["K"] = self.getType["O"] = "W"
		for card, num in mode.cardCnt.items():
			if card[0] != "F":
				continue
			for i in range(0, num):
				self.deck.append(card)
		shuffle(self.deck)
		shuffle(mode.identities)
		shuffle(mode.occupations)
		self.players = []
		for i in range(0, mode.playerCnt):
			self.players.append(Player(names[i], [], []))
			self.getPlayer[names[i]] = self.players[i]
			self.players[i].identity = mode.identities[i]
			for j in range(0, mode.occupationCnt[self.players[i].identity]):
				self.players[i].occupations.append(mode.occupations.pop())
			for j in range(0, mode.playerCardCnt[self.players[i].identity]):
				self.players[i].cards.append(self.deck.pop())
		mode.prepare(server, self.players)
		for card, num in mode.cardCnt.items():
			if card[0] == 'F':
				continue
			for i in range(0, num):
				self.deck.append(f"{card}-{i}")
		shuffle(self.deck)
		return
	def listWithout(self, name : str) :
		res = []
		for i in range(0, len(self.names)):
			if self.names[i] != name:
				res.append(self.names[i])
		return res
	def getState(self) -> str:
		res = ""
		for player in self.players:
			res += f"Name : {player.name:^12s}, Identity : "
			if player.alive:
				tmp = "Unknown"
				res += f"{tmp:^10s}"
			else:
				res += f"{player.identity:^10s}"
			res += f", Occupations (Used) : {player.usedOccuptions}\n"
		res += "\nCards:\n"
		mx = 0
		for player in self.players:
			if len(player.cards) > mx:
				mx = len(player.cards)
		tmp = "Pos"
		res += f"{tmp:^12s} : "
		for i in range(0, mx):
			res += f"{i:^3d}"
		res += "\n"
		for player in self.players:
			res = res + f"{player.name:^12s} : "
			if player.alive:
				for i in range(0, len(player.cards)):
					res += f"{player.cards[i][0]:^3s}"
			else:
				res = res + "(Dead)"
			res += "\n"
		if len(self.deck):
			if self.deck[-1][0] == "K":
				res += f"\nThere are {len(self.deck)} cards in the deck and the card on the top of the deck is a W-Card.\n"
			else:
				res += f"\nThere are {len(self.deck)} cards in the deck and the card on the top of the deck is a {self.deck[-1][0]}-Card.\n"
		else:
			res += "\nThe deck is empty.\n"
		return res
	def getDetail(self) -> str:
		res = ""
		for player in self.players:
			res += f"Name : {player.name:^12s}, Identity : {player.identity:^10s}, Occupations : {player.occupations}\n"
		res += "\nCards:\n"
		for player in self.players:
			if player.alive:
				for i in range(0, len(player.cards)):
					res += f"{player.cards[i]:<11s}"
			else:
				res += "(Dead)"
			res += "\n"
		if len(self.deck):
			res += f"\nThere are {len(self.deck)} cards in the deck and the card on the top of the deck is a {self.deck[-1]}.\n"
		else:
			res += "\nThe deck is empty.\n"
		return res
	def sendState(self, player : Player) -> None:
		state = self.getState()
		detail = self.getDetail()
		if player.alive:
			msg = state + f"\nName : {player.name}, Identity : {player.identity}, Occupations : {player.occupations}\nCards : "
			for i in range(0, len(player.cards)):
				msg += f"{player.cards[i]:<11s}"
			msg += "\n"
		else:
			msg = detail
		sendCmd(self.server, [player.name])
		sendMsg(self.server, [player.name], msg)
		return
	def sendStateAll(self) -> None:
		for player in self.players:
			self.sendState(player)
		return
	def getTradeList(self, player : Player) -> list[str]:
		if not "F-Trade" in player.cards:
			return []
		# todo : Trader
		types = []
		res = []
		flag = True
		for card in player.cards:
			if card == "F-Trade" and flag:
				flag = False
				continue
			types.append(self.getType[card])
		for i in range(0, len(self.players)):
			if self.players[i].name == player.name:
				continue
			if not self.players[i].alive:
				continue
			for card in self.players[i].cards:
				if self.getType[card] in types:
					res.append(self.players[i].name)
					break
		return res
	def legalCard(self, player : Player, card : str, cardsStart : list[str]) -> bool:
		if not card in player.cards:
			return False
		cardCnt = len(player.cards) - 1
		fCnt = 0
		sumCard = 0
		cntAlive = 0
		for i in range(0, len(player.cards)):
			if player.cards[i][0] == "F":
				fCnt += 1
		for i in range(0, len(self.players)):
			if self.players[i].alive:
				sumCard += len(self.players[i].cards)
				cntAlive += 1
		sumCard -= 1
		if card == "F-Place":
			return cardCnt >= 1
		elif card == "F-Give":
			return cardCnt >= 1
		elif card == "F-Rob":
			return sumCard - cardCnt >= 1
		elif card == "F-Trade":
			return len(self.getTradeList(player)) > 0
		elif card == "F-Shuffle":
			return True
		elif card == "F-Eat":
			return True
		elif card == "F-Hunt":
			return True
		elif card == "F-Skip":
			return True
		elif card == "F-Pardon":
			return False
		elif card == "F-Noway":
			return False
		elif card == "F-Shot":
			return True
		elif card.startswith("W-Best"):
			return card in cardsStart
		elif card.startswith("W-Apple"):
			return cntAlive >= 2 and card in cardsStart
		elif card.startswith("W-Liquor"):
			return cntAlive >= 2 and card in cardsStart
		elif card.startswith("W-Good"):
			return card in cardsStart
		elif card.startswith("W-Fake"):
			# todo : Sage
			return False
		elif card.startswith("W-Toxic"):
			return False
		elif card.startswith("K-King"):
			return False
		elif card.startswith("O-King"):
			return False
		elif card.startswith("G-Gold"):
			# todo : Detective
			return fCnt >= 3 and card in cardsStart
		elif card.startswith("G-Common"):
			return False
		elif card.startswith("G-Broken"):
			return False
		elif card.startswith("G-Fake"):
			# todo Detective
			return False
		assert(0)
		return False
	def legal(self, player : Player, lft : int, cardsStart : list[str]) -> list[str]:
		res = []
		for card in player.cards:
			if self.legalCard(player, card, cardsStart):
				res.append(card)
		if lft:
			res.append("pick")
		else:
			res.append("end")
		return res
	def getOperation(self, player : Player, lft : int, cardsStart : list[str]) -> str:
		return interact.askQuestion(self.server, player.name, "Please operate.", "Invalid! Try again!", makeDict(self.legal(player, lft, cardsStart)))
	def getObjectCard(self, player : Player, types : list[str] = ["F", "W", "G"]) -> str:
		trans = []
		for card in player.cards:
			if self.getType[card] in types:
				trans.append(card)
		trans = makeDict(trans)
		return interact.askQuestion(self.server, player.name, "Please choose a card.", "Invalid! Try again!", trans)
	def getObjectPlayer(self, player : Player, names : list[str] = []) -> str:
		if names == []:
			names = self.names
		trans = {}
		for i in range(0, len(names)):
			if self.getPlayer[names[i]].alive and names[i] != player.name:
				trans[names[i]] = names[i]
		return interact.askQuestion(self.server, player.name, "Please choose a player.", "Invalid! Try again!", trans)
	def leaveHand(self, player : Player, card : str):
		if card in player.cardsLast:
			player.cardsLast.remove(card)
		if card.startswith("G-Broken"):
			trans = {}
			trans["y"] = trans["Y"] = "1"
			trans["n"] = trans["N"] = "0"
			res = interact.askQuestion(self.server, player.name, f"The {card} left your hand. Do you want to discard the {card}? (y / n)", "Invalid! Try again!", trans)
			res = int(res)
			if res:
				if card in self.deck:
					self.deck.remove(card)
				if card in self.pile:
					self.pile.remove(card)
				for i in range(0, len(self.players)):
					if card in self.players[i].cards:
						self.players[i].cards.remove(card)
				self.sendStateAll()
				sendMsg(self.server, self.names, f"The {card} broke.")
		if card[0] in ["K", "O"]:
			self.putBack(player, 1)
		return
	def putBack(self, player : Player, num : int) -> None:
		if len(player.cards) < num:
			num = len(player.cards)
		if not num:
			return
		sendMsg(self.server, self.listWithout(player.name), f"{player.name} should put {num} cards back to the deck.")
		while num:
			card = interact.askQuestion(self.server, player.name, f"You should put {num} cards back to the deck. Choose one.", "Invalid! Try again!", makeDict(player.cards))
			num -= 1
			player.cards.remove(card)
			#if card in player.cardsLast:
			#	player.cardsLast.remove(card)
			#if card[0] in ["K", "O"]:
			#	self.putBack(player, 1)
			self.deck.insert(randint(0, len(self.deck) + 1), card)
			self.leaveHand(player, card)
			self.sendStateAll()
			sendMsg(self.server, self.names, f"{player.name} put a {card[0]}-Card back to the deck.")
		return
	def useGold(self, player : Player, num : int = 3) -> None:
		sendMsg(self.server, self.listWithout(player.name), f"{player.name} should put {num} F-Cards back to the deck.")
		while num:
			cards = []
			for card in player.cards:
				if card[0] == "F":
					cards.append(card)
			card = interact.askQuestion(self.server, player.name, f"You should put {num} F-Cards back to the deck. Choose one.", "Invalid! Try again!", makeDict(cards))
			num -= 1
			player.cards.remove(card)
			self.deck.insert(randint(0, len(self.deck) + 1), card)
			self.leaveHand(player, card)
			self.sendStateAll()
			sendMsg(self.server, self.names, f"{player.name} put a F-Card back to the deck.")
		return
	def discard(self, player : Player, num : int) -> None:
		if len(player.cards) < num:
			num = len(player.cards)
		if not num:
			return
		sendMsg(self.server, self.listWithout(player.name), f"{player.name} should discard {num} cards.")
		while num:
			card = interact.askQuestion(self.server, player.name, f"You should discard {num} cards. Choose one.", "Invalid! Try again!", makeDict(player.cards))
			num -= 1
			player.cards.remove(card)
			if card[0] == "F":
				self.pile.append(card)
			self.leaveHand(player, card)
			self.sendStateAll()
			sendMsg(self.server, self.names, f"{player.name} discarded a {card}.")
		return
	def pick(self, player : Player, num : int) -> bool:
		flag = True
		while num:
			if not len(self.deck):
				flag = False
				break
			player.cards.append(self.deck.pop())
			num -= 1
		self.sendStateAll()
		return flag
	def die(self, player : Player, cur : int) -> bool:
		interact.die(self.server, player.name)
		player.alive = False
		self.sendStateAll()
		sendMsg(self.server, self.names, f"{player.name} died.\n{player.name} is {player.identity}.\n{player.name}'s cards : {player.cards}.")
		if player.identity == "Gemmer":
			return False
		cards = deepcopy(player.cards)
		player.cards = []
		for card in cards:
			if card.startswith("W-Toxic") or card.startswith("K-King") or card.startswith("O-King"):
				cards.remove(card)
		while len(cards):
			cur = (cur + 1) % len(self.players)
			player = self.players[cur]
			if not player.alive:
				continue
			card = interact.askQuestion(self.server, player.name, f"Please choose a card from {cards}.", "Invalid! Try again!", makeDict(cards))
			cards.remove(card)
			player.cards.append(card)
			self.sendStateAll()
			sendMsg(self.server, self.names, f"{player.name} chose a {card}.")
		return True
	def react(self, firEvent : tuple[str, str, str], firMsg : str) -> bool:
		stk = [firEvent]
		flag = True
		pos = 0
		cur = True
		while len(stk) and flag:
			flag = False
			msg = ""
			pos = len(stk) - 1
			for i in range(0, len(stk) - 1):
				if (not stk[i][1] in ["F-Pardon", "F-Noway"]) and (stk[i + 1][1] in ["F-Pardon", "F-Noway"]):
					pos = i
					break
			cur = ((len(stk) - pos) % 2 == 1)
			for i in range(0, len(stk)):
				if i == 0:
					msg += firMsg
				else:
					player, card, object = stk[i]
					if object != "":
						msg += f"{player} wants to {card} {object}, "
					else:
						msg += f"{player} wants to use {card}, "
				if i < pos:
					msg += "now it works.\n"
				else:
					if cur:
						msg += "now it works.\n"
					else:
						msg += "now it doesn't work.\n"
					cur = not cur
			msg += "Do you react?"
			self.sendStateAll()
			sendMsg(self.server, self.names, msg)
			reply = interact.askReact(self.server)
			for event in reply:
				# todo : Monk
				player, card = event
				object = ""
				player = self.getPlayer[player]
				if player.name == stk[-1][0]:
					continue
				if not card in player.cards:
					continue
				if not card in ["F-Pardon", "F-Noway", "F-Shot"]:
					continue
				if card == "F-Shot" and stk[-1][2] != player.name:
					continue
				player.cards.remove(card)
				self.pile.append(card)
				self.leaveHand(player, card)
				if card == "F-Shot":
					object = interact.askQuestion(self.server, player.name, "Who do you want to shot?", "Invalid! Try again!", makeDict(self.listWithout(player.name)))
				stk.append((player.name, card, object))
				flag = True
				break
			if not flag:
				while True and len(stk):
					player, card, object = stk[-1]
					player = self.getPlayer[player]
					if card == "F-Pardon":
						stk.pop()
						if stk.pop()[1] == "F-Noway":
							flag = True
							break
					elif card == "F-Noway":
						lstPlayer, lstCard, lstObject = stk[-2]
						lstPlayer = self.getPlayer[lstPlayer]
						d = makeDict(["rock", "paper", "scissors"])
						res0 = res1 = ""
						while res0 == res1:
							res0 = interact.askQuestion(self.server, lstPlayer.name, "Rock, paper, scissors!", "Invalid! Try again!", d)
							res1 = interact.askQuestion(self.server, player.name, "Rock, paper, scissors!", "Invalid! Try again!", d)
							sendMsg(self.server, self.names, f"{lstPlayer.name} : {res0}, {player.name} : {res1}")
							if res0 == res1:
								sendMsg(self.server, [lstPlayer.name], "Please try again.")
								sendMsg(self.server, [player.name], "Please try again.")
						if (res1 == "paper" and res0 == "rock") or (res1 == "scissors" and res0 == "paper") or (res1 == "rock" and res0 == "scissors"):
							sendMsg(self.server, [player.name], f"You win and and get {lstCard}!")
							sendMsg(self.server, self.listWithout(player.name), f"{player.name} wins and gets {lstCard}!")
							stk.pop()
							stk.pop()
							self.pile.remove(lstCard)
							player.cards.append(lstCard)
						else:
							sendMsg(self.server, [player.name], "You lose and get nothing.")
							sendMsg(self.server, self.listWithout(player.name), f"{player.name} loses and gets nothing.")
							stk.pop()
						flag = True
						break
					else:
						if card == "F-Shot":
							sendMsg(self.server, self.names, f"The F-Shots work at last.")
							self.putBack(self.getPlayer[object], len(stk))
						break
		return len(stk) > 0
	def run(self) -> dict[str, int]:
		# todo : cardid -> cardname, interact, react
		cur = len(self.players) - 1
		self.sendStateAll()
		running = True
		while running:
			cur = (cur + 1) % len(self.players)
			player = self.players[cur]
			if not player.alive:
				continue
			sendMsg(self.server, [player.name], "It's your turn.")
			sendMsg(self.server, self.listWithout(player.name), f"It's {player.name}'s turn.")
			# todo : Collector
			lft = 1
			cardsStart = deepcopy(player.cards)
			while running:
				card = self.getOperation(player, lft, cardsStart)
				if card == "pick":
					running = self.pick(player, 1)
					lft = 0
					sendMsg(self.server, self.names, f"{player.name} picked.")
				elif card == "end":
					res = 1
					for card in player.cards:
						if card.startswith("W-Toxic") or card.startswith("K-King") or card.startswith("O-King"):
							trans = {}
							trans["y"] = trans["Y"] = "1"
							trans["n"] = trans["N"] = "0"
							res = interact.askQuestion(self.server, player.name, "You're gonna die. Are you sure? (y / n)", "Invalid! Try again!", trans)
							res = int(res)
							break
					if res:
						self.sendStateAll()
						sendMsg(self.server, self.names, f"{player.name} ended his operations.")
						break
				else:
					player.cards.remove(card)
					if card[0] == "F":
						self.pile.append(card)
					self.leaveHand(player, card)
					self.sendStateAll()
					if card == "F-Place":
						object = self.getObjectCard(player)
						if self.react((player.name, card, ""), f"{player.name} wants to place a {object[0]}-Card, "):
							player.cards.remove(object)
							pos = int(interact.askQuestion(self.server, player.name, f"Please choose the position to place the card (0 to {len(self.deck)}).", "Invalid! Try again!", makeDict(range(0, len(self.deck) + 1))))
							pos = len(self.deck) - pos
							self.deck.insert(pos, object)
							self.leaveHand(player, object)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Place works at last.\n{player.name} placed a {object[0]}-Card.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Place doesn't work at last.")
					elif card == "F-Give":
						object1 = self.getObjectCard(player)
						object2 = self.getObjectPlayer(player)
						object2 = self.getPlayer[object2]
						if self.react((player.name, card, ""), f"{player.name} wants to give a {object1[0]}-Card to {object2.name}, "):
							player.cards.remove(object1)
							object2.cards.append(object1)
							self.leaveHand(player, object1)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Give works at last.\n{player.name} gave a {object1[0]}-Card to {object2.name}.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Give doesn't work at last.")
					elif card == "F-Rob":
						object1 = self.getObjectPlayer(player)
						object1 = self.getPlayer[object1]
						if self.react((player.name, card, ""), f"{player.name} wants to rob a card from {object1.name}, "):
							pos = int(interact.askQuestion(self.server, player.name, "Please choose the card to rob.", "Invalid! Try again!", makeDict(range(0, len(object1.cards)))))
							object2 = object1.cards[pos]
							object1.cards.remove(object2)
							player.cards.append(object2)
							self.leaveHand(object1, object2)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Rob works at last.\n{player.name} robbed a {object2[0]}-Card from {object1.name}.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Rob doesn't work at last.")
					elif card == "F-Trade":
						# todo : Trader
						object1 = self.getObjectPlayer(player, self.getTradeList(player))
						object1 = self.getPlayer[object1]
						object2 = self.getObjectCard(player)
						if self.react((player.name, card, ""), f"{player.name} wants to trade a {object2[0]}-Card with {object1.name}, "):
							object3 = self.getObjectCard(object1)
							player.cards.remove(object2)
							object1.cards.append(object2)
							player.cards.append(object3)
							object1.cards.remove(object3)
							self.leaveHand(player, object2)
							self.leaveHand(object1, object3)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-trade works at last.\n{player.name} traded a {object2[0]}-Card with {object1.name}.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Trade doesn't work at last.")
					elif card == "F-Shuffle":
						if self.react((player.name, card, ""), f"{player.name} wants to shuffle, "):
							cnt = len(player.cards)
							self.deck += player.cards
							player.cards = []
							shuffle(self.deck)
							while cnt:
								player.cards.append(self.deck.pop())
								cnt -= 1
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Shuffle works at last.\n{player.name} shuffled.\n")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Shuffle doesn't work at last.")
					elif card == "F-Eat":
						if self.react((player.name, card, ""), f"{player.name} wants to eat, "):
							running = self.pick(player, 2)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Eat works at last.\n{player.name} ate.\n")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Eat doesn't work at last.")
					elif card == "F-Hunt":
						if self.react((player.name, card, ""), f"{player.name} wants to hunt, "):
							if len(self.deck):
								pos = int(interact.askQuestion(self.server, player.name, f"Please choose the position (0 to {len(self.deck) - 1}).", "Invalid! Try again!", makeDict(range(0, len(self.deck)))))
								player.cards.append(self.deck.pop(pos))
								self.sendStateAll()
								sendMsg(self.server, self.names, f"{player.name}'s F-Hunt works at last.\n{player.name} hunted.\n")
							else:
								running = False
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Hunt doesn't work at last.")
					elif card == "F-Skip":
						if self.react((player.name, card, ""), f"{player.name} wants to skip, "):
							sendMsg(self.server, self.names, f"{player.name}'s F-Skip works at last.\n{player.name} skipped and ended his operations.")
							break
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Skip doesn't work at last.")
					elif card == "F-Shot":
						object = self.getObjectPlayer(player)
						if not self.react((player.name, card, object), f"{player.name} wants to shot {object}, "):
							sendMsg(self.server, self.names, f"{player.name}'s F-Shot doesn't work at last.")
					elif card == "W-Best":
						running = self.pick(player, 3)
						sendMsg(self.server, self.names, f"{player.name} drank {card}.\n")
					elif card == "W-Apple":
						object = self.getObjectPlayer(player)
						object = self.getPlayer[object]
						running = self.pick(object, 2)
						running = self.pick(player, 2)
						sendMsg(self.server, self.names, f"{player.name} drank {card} with {object.name}.\n")
					elif card == "W-Liquor":
						running = self.pick(player, 3)
						sendMsg(self.server, self.names, f"{player.name} drank {card}.\n")
						if running:
							for _ in range(0, 3):
								object1 = self.getObjectCard(player)
								object2 = self.getObjectPlayer(player, self.players)
								object2 = self.getPlayer[object2]
								player.cards.remove(object1)
								object2.cards.append(object1)
								self.leaveHand(player, object1)
								self.sendStateAll()
								sendMsg(self.server, self.names, f"{player.name}'s F-Give works at last.\n{player.name} gave a {object1[0]}-Card to {object2.name}.")
					elif card == "W-Good":
						running = self.pick(player, 1)
					elif card == "W-Fake":
						# Sage
						pass
					elif card == "G-Gold":
						# todo : Detective
						sendMsg(self.server, self.names, f"{player.name} used G-Gold.\n")
						self.useGold(player)
						object = self.getObjectPlayer(player)
						object = self.getPlayer[object]
						sendMsg(self.server, [player.name], f"{object.name} is the {object.identity}.")
					elif card == "G-Fake":
						# Detective
						pass
			player.cardsLast = player.cards
			for card in player.cards:
				if card.startswith("W-Toxic") or card.startswith("K-King") or card.startswith("O-King"):
					running = self.die(player, deepcopy(cur))
					break
			if player.identity == "Gemmer":
				for card in player.cards:
					if card.startswith("G") and not card.startswith("G-Fake") and card in player.cardsLast:
						running = False
		self.mode.end(self.players)
		winners = ["Gemmer", "Spy"]
		winnersName = []
		for player in self.players:
			if player.identity == "Gemmer" and not player.alive:
				winners = ["Guard"]
		for player in self.players:
			if player.identity == "Survivor" and player.alive:
				winners = ["Survivor"]
		res = {}
		for player in self.players:
			if player.identity in winners:
				sendMsg(self.server, [player.name], f"You won!")
				winnersName.append(player.name)
				res[player.name] = self.mode.winDiff[player.identity]
			else:
				sendMsg(self.server, [player.name], f"You lose.")
				res[player.name] = self.mode.loseDiff[player.identity]
		sendMsg(self.server, self.names, f"The winners are {winnersName}. (Their identities are {winners}.)")
		return res