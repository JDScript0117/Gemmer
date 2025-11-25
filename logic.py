import interact
from constants import *
from socket import socket
from random import randint, shuffle, choice, sample
from copy import deepcopy
from time import sleep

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
		interact.sendCommand(server, player, cmd)
	return

def askQuestion(server : socket, player : str, question : str, fail : str, trans : dict[str, str]) -> str:
	interact.askQuestion(server, player, question, fail, trans)
	return interact.getAnswer(server, player)

def getReaction(server : socket, players : list[str]) -> tuple[str, str]:
	events : list[tuple[str, float, str]] = []
	for player in players:
		tick, card = interact.getReaction(server, player)
		if card == "None":
			continue
		events.append((player, tick, card))
	res : tuple[str, float, str] = ("None", 0.0, "None")
	for event in events:
		if res == ("None", 0.0, "None"):
			res = event
		elif event[1] < res[1]:
			res = event
	return (res[0], res[2], "")

class Player:
	name : str
	identity : str
	occupations : list[str]
	usedOccupations : list[str]
	cards : list[str]
	cardsLast : list[str]
	alive : bool
	showIdentity : bool
	def __init__(self, name : str, identity : str, occupations : list) -> None:
		self.name = name
		self.identity = identity
		self.occupations = occupations
		self.usedOccupations = []
		self.cards = []
		self.cardsLast = []
		self.alive = True
		self.showIdentity = False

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
		for occupation in banned:
			self.occupations.remove(occupation)
		for player in players:
			sendMsg(server, [player.name], f"The banned occupations are {banned}.")
		gemmer = Player
		survivor = Player
		for player in players:
			if player.identity == "Gemmer":
				gemmer = player
			if player.identity == "Survivor":
				survivor = player
		sendMsg(server, [gemmer.name], f"{survivor.name} is the Survivor.")
		reply = askQuestion(server, survivor.name, f"Which occupation do you want? Choose one from {self.occupations}.", "Invalid! Try again!", makeDict(self.occupations))
		self.occupations.remove(reply)
		survivor.identity = reply
		for player in players:
			sendMsg(server, [player.name], f"The survivor chose {reply} as his identity.\nThe left occupations are {self.occupations}.")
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
		for card, num in mode.cardCnt.items():
			if card[0] == 'F':
				continue
			for i in range(0, num):
				self.deck.append(f"{card}-{i}")
		shuffle(self.deck)
		self.sendStateAll()
		mode.prepare(server, self.players)
		# no occupations:
		for player in self.players:
			player.occupations = []
			if not player.identity in self.mode.identities:
				player.identity = "Survivor"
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
			if player.showIdentity:
				res += f"{player.identity:^10s}"
			else:
				tmp = "Unknown"
				res += f"{tmp:^10s}"
			res += f", Occupations (used) : {player.usedOccupations}\n"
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
			if player.showIdentity:
				res += f"Name : {player.name:^12s}, Identity : {player.identity:^10s} ( visible ), Occupations (used) : {player.usedOccupations}, Occupations (unused) : {player.occupations}\n"
			else:
				res += f"Name : {player.name:^12s}, Identity : {player.identity:^10s} (invisible), Occupations (used) : {player.usedOccupations}, Occupations (unused) : {player.occupations}\n"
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
			msg = state + f"\nName : {player.name}, Identity : {player.identity}, Occupations (Unused) : {player.occupations}, Occupations (Used) : {player.usedOccupations}\nCards : "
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
		types = []
		res = []
		flag = True
		for card in player.cards:
			if card == "F-Trade" and flag:
				flag = False
				continue
			types.append(self.getType[card[0]])
		for i in range(0, len(self.players)):
			if self.players[i].name == player.name:
				continue
			if not self.players[i].alive:
				continue
			for card in self.players[i].cards:
				if self.getType[card[0]] in types:
					res.append(self.players[i].name)
					break
		return res
	def getTraderTradeList(self, player : Player) -> list[str]:
		if not "F-Trade" in player.cards and not "Trader" in player.occupations:
			return []
		types = []
		res = []
		flag = True
		for card in player.cards:
			if card == "F-Trade" and flag:
				flag = False
				continue
			types.append(self.getType[card[0]])
		if "F" in types or "G" in types:
			types = ["F", "W", "G"]
		for i in range(0, len(self.players)):
			if self.players[i].name == player.name:
				continue
			if not self.players[i].alive:
				continue
			for card in self.players[i].cards:
				if self.getType[card[0]] in types:
					res.append(self.players[i].name)
					break
		return res
	def legalSkill(self, player : Player, skill : str) -> bool:
		cntAlive = 0
		cntHasUnshownCard = 0
		cntUnshownIdentities = 0
		for i in range(0, len(self.players)):
			if self.players[i].alive:
				cntAlive += 1
			if len(self.players[i].cards):
				cntHaveCard += 1
			if not self.players[i].showIdentity and self.players[i].identity != skill:
				cntUnshownIdentities += 1
			for card in self.players[i].cards:
				if not card[0] in ["K", "O"]:
					cntHasUnshownCard += 1
					break
		if skill == "King":
			return True
		elif skill == "Knight":
			return False
		elif skill == "Liar":
			return False
		elif skill == "Doctor":
			return False
		elif skill == "Trader":
			return len(self.getTraderTradeList(player)) > 0
		elif skill == "Monk":
			return False
		elif skill == "Collector":
			return False
		elif skill == "Detective":
			return False
		elif skill == "Sage":
			return False
		elif skill == "Sorcerer":
			return True
		elif skill == "Magician":
			return cntUnshownIdentities >= 2 or cntHasUnshownCard >= 2
		elif skill == "Psychopomp":
			return False
		elif skill == "Judge":
			return cntAlive >= 2
		elif skill == "Alcoholic":
			return False
		else:
			assert(0)
		return False
	def legalSkillsList(self, player : Player):
		res = []
		for skill in player.occupations:
			if self.legalSkill(player, skill):
				res.append(skill)
		if player.identity in self.mode.occupations and not player.showIdentity:
			if self.legalSkill(player, player.identity):
				res.append(player.identity)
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
			return len(self.deck) > 0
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
		else:
			assert(0)
		return False
	def legalCardsList(self, player : Player, lft : int, cardsStart : list[str]) -> list[str]:
		res = []
		for card in player.cards:
			if self.legalCard(player, card, cardsStart):
				res.append(card)
		if lft:
			res.append("pick")
		else:
			res.append("end")
		if len(self.legalSkillsList(player)) > 0:
			res.append("skill")
		return res
	def getOperation(self, player : Player, lft : int, cardsStart : list[str]) -> str:
		return askQuestion(self.server, player.name, "Please operate.", "Invalid! Try again!", makeDict(self.legalCardsList(player, lft, cardsStart)))
	def getSkill(self, player : Player) -> str:
		return askQuestion(self.server, player.name, "Please choose the skill.", "Invalid! Try again!", makeDict(self.legalSkillsList(player)))
	def getObjectCard(self, player : Player, types : list[str] = ["F", "W", "G"]) -> str:
		trans = []
		for card in player.cards:
			if self.getType[card[0]] in types:
				trans.append(card)
		trans = makeDict(trans)
		return askQuestion(self.server, player.name, "Please choose a card.", "Invalid! Try again!", trans)
	def getObjectPlayer(self, player : Player, names : list[str] = []) -> str:
		if names == []:
			names = self.listWithout(player.name)
		trans = {}
		for i in range(0, len(names)):
			if self.getPlayer[names[i]].alive:
				trans[names[i]] = names[i]
		return askQuestion(self.server, player.name, "Please choose a player.", "Invalid! Try again!", trans)
	def leaveHand(self, player : Player, card : str, flag : bool = True):
		if card in player.cardsLast:
			player.cardsLast.remove(card)
		self.sendStateAll()
		if card.startswith("G-Broken"):
			trans = {}
			trans["y"] = trans["Y"] = "1"
			trans["n"] = trans["N"] = "0"
			res = askQuestion(self.server, player.name, f"The {card} left your hand. Do you want to discard the {card}? (y / n)", "Invalid! Try again!", trans)
			res = int(res)
			if res:
				if card in self.deck:
					self.deck.remove(card)
				if card in self.pile:
					self.pile.remove(card)
				for i in range(0, len(self.players)):
					if card in self.players[i].cards:
						self.players[i].cards.remove(card)
				sendMsg(self.server, self.names, f"The {card} broke.")
		if flag and card[0] in ["K", "O"]:
			self.putBack(player, 1)
		return
	def putBack(self, player : Player, num : int) -> None:
		if len(player.cards) < num:
			num = len(player.cards)
		if not num:
			return
		sendMsg(self.server, self.listWithout(player.name), f"{player.name} should put {num} cards back to the deck.")
		cnt = 0
		while num:
			card = askQuestion(self.server, player.name, f"You should put {num} cards back to the deck. Choose one.", "Invalid! Try again!", makeDict(player.cards))
			num -= 1
			player.cards.remove(card)
			self.deck.insert(randint(0, len(self.deck) + 1), card)
			self.leaveHand(player, card, False)
			if card[0] in ["K", "O"]:
				cnt += 1
			sendMsg(self.server, self.names, f"{player.name} put a {card[0]}-Card back to the deck.")
		self.putBack(player, cnt)
		return
	def useGold(self, player : Player, num : int = 3) -> None:
		sendMsg(self.server, self.listWithout(player.name), f"{player.name} should put {num} F-Cards back to the deck.")
		while num:
			cards = []
			for card in player.cards:
				if card[0] == "F":
					cards.append(card)
			card = askQuestion(self.server, player.name, f"You should put {num} F-Cards back to the deck. Choose one.", "Invalid! Try again!", makeDict(cards))
			num -= 1
			player.cards.remove(card)
			self.deck.insert(randint(0, len(self.deck) + 1), card)
			self.leaveHand(player, card)
			sendMsg(self.server, self.names, f"{player.name} put a F-Card back to the deck.")
		return
	def discard(self, player : Player, num : int) -> None:
		if len(player.cards) < num:
			num = len(player.cards)
		if not num:
			return
		sendMsg(self.server, self.listWithout(player.name), f"{player.name} should discard {num} cards.")
		cnt = 0
		while num:
			card = askQuestion(self.server, player.name, f"You should discard {num} cards. Choose one.", "Invalid! Try again!", makeDict(player.cards))
			num -= 1
			player.cards.remove(card)
			if card[0] == "F":
				self.pile.append(card)
			self.leaveHand(player, card, False)
			if card[0] in ["K", "O"]:
				cnt += 1
			sendMsg(self.server, self.names, f"{player.name} discarded a {card}.")
		self.putBack(player, cnt)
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
	def checkDying(self, player : Player) -> bool:
		for card in player.cards:
			if card.startswith("W-Toxic") or card.startswith("K-King") or card.startswith("O-King"):
				return True
		return False
	def die(self, player : Player, cur : int) -> bool:
		interact.die(self.server, player.name)
		player.alive = False
		player.showIdentity = True
		self.sendStateAll()
		sendMsg(self.server, self.names, f"{player.name} died.\n{player.name} is {player.identity}.\n{player.name}'s cards : {player.cards}.")
		if player.identity == "Gemmer":
			return False
		cards = deepcopy(player.cards)
		player.cards = []
		i = 0
		while i < len(cards):
			if cards[i].startswith("W-Toxic") or cards[i].startswith("K-King") or cards[i].startswith("O-King"):
				cards.remove(cards[i])
			else:
				i += 1
		while len(cards):
			cur = (cur + 1) % len(self.players)
			player = self.players[cur]
			if not player.alive:
				continue
			card = askQuestion(self.server, player.name, f"Please choose a card from {cards}.", "Invalid! Try again!", makeDict(cards))
			cards.remove(card)
			player.cards.append(card)
			self.sendStateAll()
			sendMsg(self.server, self.names, f"{player.name} chose a {card}.")
		return True
	def drink(self, player : Player):
		pass
	def react(self, firEvent : tuple[str, str, str], firMsg : str) -> bool:
		stk = [firEvent]
		flag = True
		pos = 0
		cur = True
		while flag and len(stk):
			flag = False
			msgs = []
			state = 2
			lstShot = ("", "", "")
			for i in range(len(stk) - 1, -1, -1):
				player, card, object = stk[i]
				msg = ""
				if i == 0:
					msg += firMsg
				elif object == "":
					msg += f"{player} wants to use {card}"
				else:
					msg += f"{player} wants to shot {object}"
				if state == 0:
					msg += ", now it doesn't work."
					state = 2
				elif state == 1:
					msg += ", now it may work."
					if not card in ["F-Pardon", "F-Noway"]:
						state = 2
				else:
					msg += ", now it works."
					if card == "F-Pardon":
						state = 0
					elif card == "F-Noway":
						state = 1
					elif lstShot == ("", "", ""):
						lstShot = stk[i]
				msg += "\n"
				msgs.append(msg)
			msgs.reverse()
			msg = ""
			for i in msgs:
				msg += i
			self.sendStateAll()
			sendMsg(self.server, self.names, msg)
			sleep(THINKING_TIME)
			legalPlayers = []
			for player in self.players:
				# todo : Monk
				legalCards = {}
				if "F-Pardon" in player.cards and player.name != stk[-1][0]:
					legalCards["p"] = legalCards["P"] = "F-Pardon"
				if "F-Noway" in player.cards and player.name != stk[-1][0]:
					legalCards["n"] = legalCards["N"] = "F-Noway"
				if "F-Shot" in player.cards and player.name == lstShot[2]:
					legalCards["s"] = legalCards["S"] = "F-Shot"
				if legalCards:
					legalPlayers.append(player.name)
					interact.askReact(self.server, player.name, "Do you react? (p / n / s) ", "Invalid! Try again!", legalCards)
			event = getReaction(self.server, legalPlayers)
			if event != ("None", "None", ""):
				player = self.getPlayer[event[0]]
				player.cards.remove(event[1])
				stk.append(event)
				flag = True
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
						d = {}
						d["r"] = d["R"] = "rock"
						d["p"] = d["P"] = "paper"
						d["s"] = d["S"] = "scissors"
						res0 = res1 = ""
						while res0 == res1:
							interact.askQuestion(self.server, lstPlayer.name, "Rock, paper, scissors! (r / p / s) ", "Invalid! Try again!", d)
							interact.askQuestion(self.server, player.name, "Rock, paper, scissors! (r / p / s) ", "Invalid! Try again!", d)
							res0 = interact.getAnswer(self.server, lstPlayer.name)
							res1 = interact.getAnswer(self.server, player.name)
							sendMsg(self.server, self.names, f"{lstPlayer.name} : {res0}, {player.name} : {res1}.")
							if res0 == res1:
								sendMsg(self.server, [lstPlayer.name, player.name], "Please try again.")
						if (res1 == "paper" and res0 == "rock") or (res1 == "scissors" and res0 == "paper") or (res1 == "rock" and res0 == "scissors"):
							stk.pop()
							stk.pop()
							self.pile.remove(lstCard)
							player.cards.append(lstCard)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name} wins and gets {lstCard}!")
						else:
							sendMsg(self.server, self.names, f"{player.name} loses and gets nothing.")
							stk.pop()
						flag = True
						break
					else:
						if card == "F-Shot":
							num = 0
							for i in range(len(stk) - 1, -1, -1):
								player, card, object = stk[i]
								if state == 0:
									state = 2
								elif state == 1:
									if not card in ["F-Pardon", "F-Noway"]:
										state = 2
								else:
									if card == "F-Pardon":
										state = 0
									elif card == "F-Noway":
										state = 1
									else:
										num += 1
							sendMsg(self.server, self.names, f"The F-Shots work at last.")
							self.putBack(self.getPlayer[object], num)
							return True
						else:
							break
		return len(stk) > 0
	def run(self) -> dict[str, int]:
		cur = len(self.players) - 1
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
					if self.checkDying(player):
						trans = {}
						trans["y"] = trans["Y"] = "1"
						trans["n"] = trans["N"] = "0"
						res = res and int(askQuestion(self.server, player.name, "You're gonna die. Are you sure? (y / n)", "Invalid! Try again!", trans))
						self.sendState(player)
					if player.identity == "Gemmer":
						for card in player.cards:
							if card.startswith("G") and not card.startswith("G-Fake") and card in player.cardsLast:
								for i in range(0, len(self.players)):
									if not self.players[i].identity in self.mode.identities or self.players[i].identity == "Survivor" and self.players[i].alive:
										trans = {}
										trans["y"] = trans["Y"] = "1"
										trans["n"] = trans["N"] = "0"
										res = res and int(askQuestion(self.server, player.name, "You're gonna win, but the Survivor is still alive. Are you sure? (y / n)", "Invalid! Try again!", trans))
										self.sendState()
										break
								break
					if res:
						self.sendStateAll()
						sendMsg(self.server, self.names, f"{player.name} ended his operations.")
						break
				elif card == "skill":
					skill = self.getSkill(player)
					if skill == player.identity:
						trans = {}
						trans["y"] = trans["Y"] = "1"
						trans["n"] = trans["N"] = "0"
						res = int(askQuestion(self.server, player.name, f"Pay attention, {player.identity} is your identity. Are you sure? (y / n)", "Invalid! Try again!", trans))
						self.sendState(player)
						if not res:
							continue
					if skill == player.identity:
						assert(player.showIdentity == False)
						player.showIdentity = True
					else:
						player.occupations.remove(skill)
						player.usedOccupations.append(skill)
					if skill == "King":
						object = self.getObjectPlayer(player)
						object = self.getPlayer[object]
						object.cards.append("O-King")
						self.sendStateAll()
						sendMsg(self.server, [self.names], f"{player.name} is the King.\nHe gave the O-King to {object.name}.")
					elif skill == "Trader":
						pass
					elif skill == "Sorcerer":
						gems = []
						for i in range(0, len(self.players[i])):
							for card in self.players[i].cards:
								if card[0] == "G":
									self.players[i].remove(card)
									gems.append((player, card))
						shuffle(gems)
						for player, card in self.cards:
							self.deck.insert(0, card)
							self.leaveHand(player, card)
						sendMsg(self.server, [self.names], f"{player.name} is the Sorcerer.\nAll the gems go down.")
					elif skill == "Magician":
						cntHasUnshownCard = 0
						cntUnshownIdentities = 0
						res = 0
						for i in range(0, len(self.players)):
							if len(self.players[i].cards):
								cntHaveCard += 1
							if not self.players[i].showIdentity and self.players[i].identity != skill:
								cntUnshownIdentities += 1
							for card in self.players[i].cards:
								if not card[0] in ["K", "O"]:
									cntHasUnshownCard += 1
						if cntHasUnshownCard <= 1:
							res = 1
						elif cntUnshownIdentities <= 1:
							res = 0
						else:
							trans = {}
							trans["c"] = trans["C"] = "0"
							trans["i"] = trans["I"] = "1"
							res = int(askQuestion(self.server, [player.name], f"Do you want to swap the identity or the card? (i / c)"))
							self.sendState(player)
						if res:
							assert(cntUnshownIdentities >= 2)
							namelist = []
							for i in range(0, len(self.players)):
								if not self.players[i].showIdentity:
									namelist.append(self.players[i].name)
							object1 = self.getObjectPlayer(player, namelist)
							namelist.remove(object1)
							object1 = self.getPlayer[object1]
							object2 = self.getObjectPlayer(player, namelist)
							object2 = self.getPlayer[object2]
							tmp = object1.identity
							object1.identity = object2.identity
							object2.identity = tmp
							sendMsg(self.server, [self.names], f"{player.name} is the Magician.\nHe swapped the identities of {object1.name} and {object2.name}.")
						else:
							assert(cntHasUnshownCard >= 2)
							namelist = []
							for i in range(0, len(self.players)):
								for card in self.players[i].cards:
									if not card[0] in ["K", "O"]:
										namelist.append(self.players[i].name)
							object1 = self.getObjectPlayer(player, namelist)
							namelist.remove(object1)
							object1 = self.getPlayer[object1]
					elif skill == "Judge":
						object = self.getObjectPlayer(player)
						object = self.getPlayer[object]
						sendMsg(self.server, [self.names], f"{player.name} is the Judge.\nHe judged {object.name}.")
						if len(object.cards) > len(player.cards):
							self.discard(object, len(object.cards) - len(player.cards))
					else:
						assert(0)
				else:
					player.cards.remove(card)
					if card[0] == "F":
						self.pile.append(card)
					self.leaveHand(player, card)
					if card == "F-Place":
						object = self.getObjectCard(player)
						if self.react((player.name, card, ""), f"{player.name} wants to place a {object[0]}-Card"):
							player.cards.remove(object)
							pos = int(askQuestion(self.server, player.name, f"Please choose the position to place the card (0 to {len(self.deck)}).", "Invalid! Try again!", makeDict(range(0, len(self.deck) + 1))))
							pos = len(self.deck) - pos
							self.deck.insert(pos, object)
							self.leaveHand(player, object)
							sendMsg(self.server, self.names, f"{player.name}'s F-Place works at last.\n{player.name} placed a {object[0]}-Card.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Place doesn't work at last.")
					elif card == "F-Give":
						object1 = self.getObjectCard(player)
						object2 = self.getObjectPlayer(player)
						object2 = self.getPlayer[object2]
						if self.react((player.name, card, ""), f"{player.name} wants to give a {object1[0]}-Card to {object2.name}"):
							player.cards.remove(object1)
							object2.cards.append(object1)
							self.leaveHand(player, object1)
							sendMsg(self.server, self.names, f"{player.name}'s F-Give works at last.\n{player.name} gave a {object1[0]}-Card to {object2.name}.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Give doesn't work at last.")
					elif card == "F-Rob":
						object1 = self.getObjectPlayer(player)
						object1 = self.getPlayer[object1]
						pos = int(askQuestion(self.server, player.name, "Please choose the card to rob.", "Invalid! Try again!", makeDict(range(0, len(object1.cards)))))
						object2 = object1.cards[pos]
						if self.react((player.name, card, ""), f"{player.name} wants to rob the {pos}-th card from {object1.name}"):
							object1.cards.remove(object2)
							player.cards.append(object2)
							self.leaveHand(object1, object2)
							sendMsg(self.server, self.names, f"{player.name}'s F-Rob works at last.\n{player.name} robbed a {object2[0]}-Card from {object1.name}.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Rob doesn't work at last.")
					elif card == "F-Trade":
						# todo : Trader
						object1 = self.getObjectPlayer(player, self.getTradeList(player))
						object1 = self.getPlayer[object1]
						object2 = self.getObjectCard(player)
						if self.react((player.name, card, ""), f"{player.name} wants to trade a {object2[0]}-Card with {object1.name}"):
							object3 = self.getObjectCard(object1)
							player.cards.remove(object2)
							object1.cards.append(object2)
							player.cards.append(object3)
							object1.cards.remove(object3)
							self.leaveHand(player, object2)
							self.leaveHand(object1, object3)
							sendMsg(self.server, self.names, f"{player.name}'s F-trade works at last.\n{player.name} traded a {object2[0]}-Card with {object1.name}.")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Trade doesn't work at last.")
					elif card == "F-Shuffle":
						if self.react((player.name, card, ""), f"{player.name} wants to shuffle"):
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
						object = self.getObjectPlayer(player, self.names)
						object = self.getPlayer[object]
						if self.react((player.name, card, ""), f"{player.name} wants {object.name} to eat"):
							running = self.pick(object, 2)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Eat works at last.\n{object.name} ate.\n")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Eat doesn't work at last.")
					elif card == "F-Hunt":
						pos = int(askQuestion(self.server, player.name, f"Please choose the position (0 to {len(self.deck) - 1}).", "Invalid! Try again!", makeDict(range(0, len(self.deck)))))
						if self.react((player.name, card, ""), f"{player.name} wants to hunt the {pos}-th card"):
							pos = len(self.deck) - 1 - pos
							player.cards.append(self.deck.pop(pos))
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name}'s F-Hunt works at last.\n{player.name} hunted the {pos}-th card.\n")
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Hunt doesn't work at last.")
					elif card == "F-Skip":
						if self.react((player.name, card, ""), f"{player.name} wants to skip"):
							sendMsg(self.server, self.names, f"{player.name}'s F-Skip works at last.\n{player.name} skipped and ended his operations.")
							break
						else:
							sendMsg(self.server, self.names, f"{player.name}'s F-Skip doesn't work at last.")
					elif card == "F-Shot":
						object = self.getObjectPlayer(player)
						if not self.react((player.name, card, object), f"{player.name} wants to shot {object}"):
							sendMsg(self.server, self.names, f"{player.name}'s F-Shot doesn't work at last.")
					elif card.startswith("W-Best"):
						running = self.pick(player, 3)
						sendMsg(self.server, self.names, f"{player.name} drank {card}.\n")
					elif card.startswith("W-Apple"):
						object = self.getObjectPlayer(player)
						object = self.getPlayer[object]
						running = self.pick(object, 2)
						running = self.pick(player, 2)
						sendMsg(self.server, self.names, f"{player.name} drank {card} with {object.name}.\n")
					elif card.startswith("W-Liquor"):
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
								sendMsg(self.server, self.names, f"{player.name}'s F-Give works at last.\n{player.name} gave a {object1[0]}-Card to {object2.name}.")
					elif card.startswith("W-Good"):
						running = self.pick(player, 1)
					elif card.startswith("W-Fake"):
						# Sage
						pass
					elif card.startswith("G-Gold"):
						# todo : Detective
						sendMsg(self.server, self.names, f"{player.name} used G-Gold.\n")
						self.useGold(player)
						object = self.getObjectPlayer(player)
						object = self.getPlayer[object]
						sendMsg(self.server, [player.name], f"{object.name} is the {object.identity}.")
					elif card.startswith("G-Fake"):
						# Detective
						pass
					else:
						assert(0)
			dying = self.checkDying(player)
			dead = False
			if dying:
				hasDoctor = False
				doctor : Player
				for i in range(0, len(self.players)):
					if ("Doctor" in self.players[i].occupations or ("Doctor" == self.players[i].identity and not self.players[i].showIdentity)) and self.players[i].name != player.name:
						hasDoctor = True
						doctor = self.players[i]
				if hasDoctor:
					res = 0
					trans = {}
					trans["y"] = trans["Y"] = "1"
					trans["n"] = trans["N"] = "0"
					res = int(askQuestion(self.server, player.name, "You're gonna die. Do you want to go to a doctor? (y / n)", "Invalid! Try again!", trans))
					if res:
						res = 0
						trans = {}
						trans["y"] = trans["Y"] = "1"
						trans["n"] = trans["N"] = "0"
						if doctor.identity == "Doctor":
							res = int(askQuestion(self.server, doctor.name, f"{player.name} is gonna die. Do you want to save him? (y / n) Pay attention, Doctor is your identity.", "Invalid! Try again!", trans))
							self.players[i].showIdentity = True
						else:
							res = int(askQuestion(self.server, doctor.name, f"{player.name} is gonna die. Do you want to save him? (y / n)", "Invalid! Try again!", trans))
							doctor.occupations.remove("Doctor")
							doctor.usedOccupations.append("Doctor")
						self.sendState(doctor)
						dying = False
						if res:
							sendMsg(self.server, self.names, f"{player.name} is gonna die, but {doctor.name} saved him.")
							cnt = 0
							for card in player.cards:
								if card.startswith("W-Toxic") or card.startswith("K-King") or card.startswith("O-King"):
									self.drink(player)
									player.cards.remove(card)
									self.leaveHand(player, card, False)
									if card[0] in ["K", "O"]:
										cnt += 1
							self.putBack(player, cnt)
							self.sendStateAll()
							sendMsg(self.server, self.names, f"{player.name} is gonna die, but {self.players[i].name} saved him.")
						else:
							dead = True
			if not dead:
				dying = self.checkDying(player)
			if dying:
				assert(not dead)
				# todo : Liar
				pass
			if dying or dead:
				running = self.die(player, cur)
				continue
			if player.identity == "Gemmer":
				for card in player.cards:
					if card.startswith("G") and not card.startswith("G-Fake") and card in player.cardsLast:
						running = False
			player.cardsLast = deepcopy(player.cards)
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
		sendMsg(self.server, self.names, f"The winners are {winnersName}. (Their identities are {winners}.)\nRating diff : {res}")
		return res
