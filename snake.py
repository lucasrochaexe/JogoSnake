# Importações necessárias para o jogo
import os           # Para limpar a tela do console
import random       # Para gerar posições aleatórias da fruta
import time         # Para criar pequenas pausas de exibição
import msvcrt       # Para leitura não-bloqueante de entrada (Windows)

# ========== CONSTANTES DO JOGO ==========
# Essas constantes definem o tamanho e as regras do jogo
LARGURA = 12                    # Largura do tabuleiro em células
ALTURA = 12                     # Altura do tabuleiro em células
PONTOS_POR_FRUTA = 10          # Pontuação ganho cada vez que a cobra come uma fruta
ARQUIVO_RANKING = "snake_ranking.txt"  # Nome do arquivo onde salva os scores
VELOCIDADE = 0.1                # Tempo em segundos entre cada movimento (menor = mais rápido)

# ========== FUNÇÕES DE INTERFACE ==========

def limpar_tela():
	"""Limpa o console para melhorar a visualização do jogo."""
	os.system("cls")


def ler_tecla_nao_bloqueante():
	"""Lê uma tecla pressionada sem bloquear o jogo. Retorna '' se nenhuma tecla foi pressionada."""
	if msvcrt.kbhit():
		return msvcrt.getch().decode('utf-8').lower()
	return ""


# ========== FUNÇÕES DE MEMÓRIA (ARQUIVO) ==========

def carregar_ranking():
	"""Carrega o ranking de jogadores do arquivo."""
	ranking = []

	# Se o arquivo não existe, retorna lista vazia
	if not os.path.exists(ARQUIVO_RANKING):
		return ranking

	# Tenta abrir o arquivo com segurança
	try:
		with open(ARQUIVO_RANKING, "r", encoding="utf-8") as arquivo:
			for linha in arquivo:
				linha = linha.strip()
				if not linha:
					continue

				# Separa nome e pontuação pelo caractere ';'
				partes = linha.rsplit(";", 1)
				if len(partes) != 2:
					continue

				nome, pontos = partes
				# Tenta converter pontos para inteiro
				try:
					ranking.append((nome, int(pontos)))
				except ValueError:
					continue
	except OSError:
		return []  # Retorna lista vazia se houver erro

	# Ordena ranking em ordem decrescente de pontuação
	ranking.sort(key=lambda item: item[1], reverse=True)
	return ranking


def salvar_pontuacao(nome, pontuacao):
	"""Salva a pontuação do jogador no arquivo de ranking."""
	try:
		# Abre arquivo em modo append (adiciona no final)
		with open(ARQUIVO_RANKING, "a", encoding="utf-8") as arquivo:
			# Escreve nome e pontuação separados por ';'
			arquivo.write(f"{nome};{pontuacao}\n")
	except OSError:
		print("Nao foi possivel salvar a pontuacao.")
		time.sleep(1)


def mostrar_ranking():
	"""Exibe o ranking dos 10 melhores jogadores."""
	ranking = carregar_ranking()
	limpar_tela()
	print("=" * 40)
	print("RANKING DOS JOGADORES")
	print("=" * 40)

	if not ranking:
		print("Nenhuma pontuacao registrada ainda.")
	else:
		# Mostra apenas os 10 primeiros do ranking (ranking[:10])
		for posicao, (nome, pontos) in enumerate(ranking[:10], start=1):
			print(f"{posicao:2d}. {nome:<20} {pontos:>5} pts")

	print("=" * 40)
	input("Pressione ENTER para voltar ao menu...")


# ========== FUNÇÕES DE LÓGICA DO JOGO ==========

def inicializar_jogo():
	"""Inicializa um novo jogo com cobra, direção e fruta."""
	# Cobra começa com 3 seg mentos na linha 6
	cobra = [(5, 6), (4, 6), (3, 6)]
	# Direção inicial: movendo para a direita (x+1, y+0)
	direcao = (1, 0)
	pontuacao = 0
	fruta = gerar_fruta(cobra)
	return cobra, direcao, pontuacao, fruta


def gerar_fruta(cobra):
	"""Gera uma nova fruta em posição aleatória que não conflita com a cobra."""
	while True:
		# Gera coordenadas aleatórias
		fruta = (random.randint(0, LARGURA - 1), random.randint(0, ALTURA - 1))
		# Verifica se a fruta não está na cobra
		if fruta not in cobra:
			return fruta


def mostrar_tabuleiro(cobra, fruta, pontuacao, jogador):
	"""Desenha o tabuleiro do jogo na tela."""
	limpar_tela()
	print("=" * 40)
	print("JOGO DA COBRINHA")
	print("=" * 40)
	print(f"Jogador: {jogador}")
	print(f"Pontuacao: {pontuacao}")
	print("Regras: nao bater na parede nem no proprio corpo.")
	print("Comandos: W(cima) S(baixo) A(esquerda) D(direita) | Q para sair")
	print("A cobra avanca automaticamente!")
	print("=" * 40)

	# Desenha a borda superior
	print("+" + "--" * LARGURA + "+")
	# Desenha cada linha do tabuleiro
	for y in range(ALTURA):
		print("|", end="")
		for x in range(LARGURA):
			pos = (x, y)
			if pos == cobra[0]:  # Cabeça da cobra (O grande)
				print("O ", end="")
			elif pos in cobra[1:]:  # Corpo da cobra (o pequeno)
				print("o ", end="")
			elif pos == fruta:  # Fruta
				print("* ", end="")
			else:  # Espaço vazio
				print("  ", end="")
		print("|")
	# Desenha a borda inferior
	print("+" + "--" * LARGURA + "+")


def ler_direcao(direcao_atual):
	"""Lé a entrada do jogador e retorna a nova direção da cobra."""
	entrada = input("Direcao (W/A/S/D): ").strip().lower()

	# Se digitar 'q', o jogador quer sair
	if entrada == "q":
		return "sair"

	# Mapa de direções: cada letra corresponde a (dx, dy)
	mapa = {
		"w": (0, -1),  # Cima
		"s": (0, 1),   # Baixo
		"a": (-1, 0),  # Esquerda
		"d": (1, 0),   # Direita
		"": direcao_atual,  # Vazio = manter direção atual
	}

	if entrada not in mapa:
		print("Comando invalido. Mantendo direcao atual...")
		time.sleep(1)
		return direcao_atual

	nova = mapa[entrada]

	# Evita voltar para trás instantaneamente (cobra não pode inverter 180 graus)
	if nova[0] == -direcao_atual[0] and nova[1] == -direcao_atual[1]:
		print("Nao pode inverter direto! Mantendo direcao atual...")
		time.sleep(1)
		return direcao_atual

	return nova


def processar_direcao_nao_bloqueante(direcao_atual):
	"""Processa entrada sem bloquear o jogo. Retorna nova direção ou código especial."""
	entrada = ler_tecla_nao_bloqueante()
	
	if not entrada:
		return direcao_atual  # Nenhuma tecla = manter direção
	
	# Se digitar 'q', o jogador quer sair
	if entrada == "q":
		return "sair"
	
	# Mapa de direções: cada letra corresponde a (dx, dy)
	mapa = {
		"w": (0, -1),  # Cima
		"s": (0, 1),   # Baixo
		"a": (-1, 0),  # Esquerda
		"d": (1, 0),   # Direita
	}
	
	if entrada not in mapa:
		return direcao_atual  # Comando inválido = manter direção
	
	nova = mapa[entrada]
	
	# Evita voltar para trás instantaneamente (cobra não pode inverter 180 graus)
	if nova[0] == -direcao_atual[0] and nova[1] == -direcao_atual[1]:
		return direcao_atual  # Tentou inverter = manter direção
	
	return nova


def mover_cobra(cobra, direcao, fruta, pontuacao):
	"""Move a cobra na direção indicada, verifica colisão com fruta e incrementa pontuação."""
	# Pega as coordenadas da cabeça atual
	cabeca_x, cabeca_y = cobra[0]
	# Descompactua a direção em dx e dy
	dx, dy = direcao
	# Calcula a nova posição da cabeça
	nova_cabeca = (cabeca_x + dx, cabeca_y + dy)
	# Adiciona a nova cabeça no início da lista
	cobra.insert(0, nova_cabeca)

	# Verifica se a cobra comeu a fruta
	comeu_fruta = nova_cabeca == fruta
	if comeu_fruta:
		# Aumenta pontuação
		pontuacao += PONTOS_POR_FRUTA
		# Gera uma nova fruta
		fruta = gerar_fruta(cobra)
	else:
		# Remove o último segmento se não comeu fruta
		cobra.pop()

	return cobra, fruta, pontuacao


def detectar_colisao(cobra):
	"""Detecta se a cobra colidiu com uma parede ou com ela mesma."""
	# Pega a posição da cabeça
	x, y = cobra[0]

	# Verifica colisão com as paredes
	if x < 0 or x >= LARGURA or y < 0 or y >= ALTURA:
		return True  # Colidiu!

	# Verifica colisão com o corpo da cobra (cobra[0] em cobra[1:])
	if cobra[0] in cobra[1:]:
		return True  # Colidiu!

	return False  # Não houve colisão


def jogar_partida(jogador):
	"""Função principal de uma partida do jogo.
	Loop contínuo até o jogador sair ou sofrer uma colisão.
	A cobra avança automaticamente, o jogador apenas controla a direção.
	"""
	# Inicializa os elementos do jogo
	cobra, direcao, pontuacao, fruta = inicializar_jogo()
	tempo_ultimo_movimento = time.time()

	while True:
		# Verifica se é hora de fazer o próximo movimento (baseado em VELOCIDADE)
		tempo_atual = time.time()
		if tempo_atual - tempo_ultimo_movimento >= VELOCIDADE:
			# Exibe o tabuleiro atual
			mostrar_tabuleiro(cobra, fruta, pontuacao, jogador)
			print("[Digite W/A/S/D para controlar ou Q para sair]")
			
			# Processa entrada do jogador (sem bloquear)
			nova_direcao = processar_direcao_nao_bloqueante(direcao)
			if nova_direcao == "sair":
				print("Voce saiu da partida.")
				return pontuacao

			# Atualiza a direção
			direcao = nova_direcao
			# Move a cobra
			cobra, fruta, pontuacao = mover_cobra(cobra, direcao, fruta, pontuacao)

			# Verifica se houve colisão (fim do jogo)
			if detectar_colisao(cobra):
				mostrar_tabuleiro(cobra, fruta, pontuacao, jogador)
				print("\nGAME OVER!")
				print(f"Pontuacao final: {pontuacao}")
				input("Pressione ENTER para continuar...")
				return pontuacao
			
			# Atualiza o tempo do último movimento
			tempo_ultimo_movimento = tempo_atual
		
		# Pequeno delay para não sobrecarregar o processador
		time.sleep(0.01)


# ========== FUNÇÃO PRINCIPAL ==========

def main():
	"""Função principal que controla o menu do jogo."""
	limpar_tela()
	print("=" * 40)
	print("Bem-vindo ao Jogo da Cobrinha!")
	print("=" * 40)
	# Pede o nome do jogador
	jogador = input("Digite o nome do jogador: ").strip()
	if not jogador:
		jogador = "Jogador"  # Nome padr\u00e3o se deixar vazio

	# Vari\u00e1vel para armazenar a melhor pontua\u00e7\u00e3o da sess\u00e3o
	melhor_pontuacao = 0

	# Loop principal do menu
	while True:
		limpar_tela()
		print("=" * 40)
		print(f"Jogador: {jogador}")
		print("1 - Jogar")
		print("2 - Ver ranking")
		print("3 - Sair")
		print("=" * 40)
		opcao = input("Escolha uma opcao: ").strip()

		# Op\u00e7\u00e3o 2: Ver ranking
		if opcao == "2":
			mostrar_ranking()
			continue

		# Op\u00e7\u00e3o 3: Sair do jogo
		if opcao == "3":
			break

		# Op\u00e7\u00e3o inv\u00e1lida
		if opcao != "1":
			print("Opcao invalida.")
			time.sleep(1)
			continue

		# Op\u00e7\u00e3o 1: Jogar uma partida
		pontuacao = jogar_partida(jogador)
		# Salva a pontua\u00e7\u00e3o no arquivo de ranking
		salvar_pontuacao(jogador, pontuacao)

		# Atualiza a melhor pontua\u00e7\u00e3o da sess\u00e3o
		if pontuacao > melhor_pontuacao:
			melhor_pontuacao = pontuacao

		print(f"\nMelhor pontuacao da sessao: {melhor_pontuacao}")
		input("Pressione ENTER para voltar ao menu...")

	# Mensagem de despedida
	print(f"\nObrigado por jogar, {jogador}!")


# Verifica se este \u00e9 o script principal (n\u00e3o foi importado)
if __name__ == "__main__":
	main()
