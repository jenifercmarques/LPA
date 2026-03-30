import os, random, sys, pygame

# Inicializa todos os modulos do Pygame
pygame.init()
pygame.mixer.init()

# Resolve caminhos para funcionar tanto em desenvolvimento quanto no .exe (PyInstaller)
def caminho_recurso(*partes):
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, *partes)


som_acerto = pygame.mixer.Sound(caminho_recurso("assets", "win.mp3"))
som_erro = pygame.mixer.Sound(caminho_recurso("assets", "loss.mp3"))
som_vitoria = pygame.mixer.Sound(caminho_recurso("assets", "vitoria.mp3"))
# Define um volume mais baixo apenas para o som de acerto.
som_acerto.set_volume(0.2)

# Define as dimensoes da janela principal do jogo
LARGURA_JANELA = 900
ALTURA_JANELA = 650

# Cria a janela do jogo e define o titulo
janela = pygame.display.set_mode((LARGURA_JANELA, ALTURA_JANELA))
pygame.display.set_caption("PandaSchool")

# Caminho da pasta que contem as imagens das letras
PASTA_ASSETS = caminho_recurso("assets")

# Fator de escala para aumentar o tamanho dos sprites
FATOR_ESCALA = 4

# Configuracoes visuais e de movimento do jogador
VELOCIDADE_JOGADOR = 1
Y_JOGADOR = ALTURA_JANELA - 90

# Configuracoes da chuva de letras
VELOCIDADE_QUEDA_LETRA = 0.2
INTERVALO_GERACAO_MS = 900

# Frases possiveis para a rodada atual
FRASES = ["df.head()", "df.info()", "df.describe()", "df.columns", "df.shape"]

# Mapeia nomes especiais de arquivo para o caractere correto
NOME_ARQUIVO_PARA_CARACTERE_ESPECIAL = {
    "ponto": ".",
}


# Carrega as imagens e identifica quais letras significam
def carrega_imagens_letras(pasta_assets, fator_escala):
    imagens_letras = {}

    # Percorre todos os arquivos da pasta
    for nome_arquivo in os.listdir(pasta_assets):
        if not nome_arquivo.lower().endswith(".png"):
            continue

        # Remove a extensao do arquivo para obter o nome do arquivo
        nome_base = os.path.splitext(nome_arquivo)[0]

        # Converte o nome do arquivo no caractere representado pela imagem, conferindo se está por extenso ou é um caractere unico
        if nome_base in NOME_ARQUIVO_PARA_CARACTERE_ESPECIAL:
            caractere = NOME_ARQUIVO_PARA_CARACTERE_ESPECIAL[nome_base]
        elif len(nome_base) == 1:
            caractere = nome_base
        else:
            continue
        
        # Carrega a imagem no pygame
        caminho_imagem = os.path.join(pasta_assets, nome_arquivo)
        imagem = pygame.image.load(caminho_imagem)
        
        # Redimensiona a imagem conforme o fator de escala escolhido.
        largura = int(imagem.get_width() * fator_escala)
        altura = int(imagem.get_height() * fator_escala)
        imagem = pygame.transform.scale(imagem, (largura, altura))

        # Salva a imagem no dicionario usando o caractere como chave.
        imagens_letras[caractere] = imagem

    return imagens_letras

# Escolhe o proximo caractere que vai cair na tela.
def escolher_caractere_para_gerar(caracteres_para_coletar, proximo_indice, opcoes):
    # Prioriza o proximo caractere correto para o jogo nao travar.
    deve_gerar_alvo = random.random() < 0.50 and proximo_indice < len(caracteres_para_coletar)
    if deve_gerar_alvo:
        return caracteres_para_coletar[proximo_indice]

    # Em outros casos, gera um caractere aleatorio qualquer.
    return random.choice(opcoes)

# Carrega todas as imagens de letras disponiveis na pasta assets.
imagens_letras = carrega_imagens_letras(PASTA_ASSETS, FATOR_ESCALA)
caracteres_disponiveis = list(imagens_letras.keys())

# Garante que o jogo nao inicie sem sprites validos.
if not caracteres_disponiveis:
    raise RuntimeError("Nenhuma imagem de caractere foi carregada em assets.")

# Fontes para os textos de acompanhamento
fonte = pygame.font.SysFont("consolas", 28)
fonte_pequena = pygame.font.SysFont("consolas", 22)
fonte_titulo = pygame.font.SysFont("consolas", 44, bold=True)
fonte_menu = pygame.font.SysFont("consolas", 18)

# Sorteia a frase alvo da rodada
frase_alvo = random.choice(FRASES)
caracteres_para_coletar = list(frase_alvo)
quantidade_coletada = 0
som_vitoria_tocado = False

# Estado inicial e dimensoes do jogador.
x_jogador = 120
largura_jogador = 60
altura_jogador = 40

# Lista de letras ativas caindo na tela e controle de tempo de geracao.
letras_caindo = []
ultimo_tempo_geracao = pygame.time.get_ticks()

# Estado do menu inicial e botao de iniciar.
em_menu = True
botao_start = pygame.Rect((LARGURA_JANELA // 2) - 120, (ALTURA_JANELA // 2) + 165, 240, 60)

# Menu de intruções do jogo
def desenhar_menu_inicial():
    # Definindo a cor de fundo da janela
    janela.fill((240, 240, 240))

    # Definindo textos principais
    titulo = fonte_titulo.render("PandaSchool", True, (30, 30, 30))
    subtitulo = fonte_pequena.render("Jogo de fixacao de comandos do pandas", True, (30, 30, 30))

    # Definindo linhas de intruções
    texto_linhas = [
        "Este jogo auxilia estudantes de dados a fixarem",
        "as principais funcoes basicas do pandas.",
        "",
        "Use as setas esquerda e direita para mover.",
        "Capture os caracteres na ordem correta do comando.",
        "Se capturar uma letra errada, voce perde uma letra correta.",
        "",
        "Clique no botao START ou pressione ENTER para iniciar.",
    ]

    # Definindo posicao dos textos principais na tela
    janela.blit(titulo, ((LARGURA_JANELA - titulo.get_width()) // 2, 100))
    janela.blit(subtitulo, ((LARGURA_JANELA - subtitulo.get_width()) // 2, 165))

    # Definindo posicao das linhas de intrucao
    y_texto = 230
    for linha in texto_linhas:
        texto = fonte_menu.render(linha, True, (40, 40, 40))
        janela.blit(texto, ((LARGURA_JANELA - texto.get_width()) // 2, y_texto))
        y_texto += 30

    # Definindo o botao de iniciar e sua interacao
    pygame.draw.rect(janela, (50, 120, 220), botao_start, border_radius=8)
    texto_start = fonte.render("START", True, (255, 255, 255))
    janela.blit(
        texto_start,
        (
            botao_start.centerx - (texto_start.get_width() // 2),
            botao_start.centery - (texto_start.get_height() // 3),
        ),
    )

    pygame.display.update()

executando = True

# Loop principal do jogo.
while executando:

    # Processa eventos da janela (fechar)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            executando = False
        if em_menu:
            if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                em_menu = False
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and botao_start.collidepoint(evento.pos):
                em_menu = False

    if em_menu:
        desenhar_menu_inicial()
        continue

    # Identifica a entrada do jogador no teclado
    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT]:
        x_jogador -= VELOCIDADE_JOGADOR
    if teclas[pygame.K_RIGHT]:
        x_jogador += VELOCIDADE_JOGADOR

    # Impede o cursor do jogador de sair da area visivel da janela
    x_jogador = max(0, min(LARGURA_JANELA - largura_jogador, x_jogador))

    # Gera novas letras em intervalos de tempo definidos
    agora = pygame.time.get_ticks()
    if agora - ultimo_tempo_geracao >= INTERVALO_GERACAO_MS and quantidade_coletada < len(caracteres_para_coletar):
        caractere_gerado = escolher_caractere_para_gerar(
            caracteres_para_coletar,
            quantidade_coletada,
            caracteres_disponiveis,
        )
        imagem = imagens_letras.get(caractere_gerado)
        if imagem:
            x_inicial = random.randint(0, LARGURA_JANELA - imagem.get_width())
            letras_caindo.append({"caractere": caractere_gerado, "x": x_inicial, "y": 0})
        ultimo_tempo_geracao = agora

    # Retangulo de colisao do jogador
    retangulo_jogador = pygame.Rect(x_jogador, Y_JOGADOR, largura_jogador, altura_jogador)

    # Atualiza posicao das letras e verifica colisao com o jogador.
    letras_caindo_atualizadas = []
    for letra_caindo in letras_caindo:
        letra_caindo["y"] += VELOCIDADE_QUEDA_LETRA
        imagem = imagens_letras.get(letra_caindo["caractere"])
        if imagem is None:
            continue

        retangulo_letra = pygame.Rect(
            letra_caindo["x"],
            letra_caindo["y"],
            imagem.get_width(),
            imagem.get_height(),
        )

        # Ao colidir, avanca no progresso se for a letra correta
        # Se for a letra errada, remove uma letra do progresso sem ficar negativo
        if retangulo_letra.colliderect(retangulo_jogador) and quantidade_coletada < len(caracteres_para_coletar):
            if letra_caindo["caractere"] == caracteres_para_coletar[quantidade_coletada]:
                quantidade_coletada += 1
                som_acerto.play()
            else:
                quantidade_coletada = max(0, quantidade_coletada - 1)
                som_erro.play()
            continue

        # Mantem apenas letras que ainda estao dentro da tela.
        if letra_caindo["y"] <= ALTURA_JANELA:
            letras_caindo_atualizadas.append(letra_caindo)

    # Substitui a lista antiga pela lista atualizada.
    letras_caindo = letras_caindo_atualizadas

    # Limpa o frame com fundo claro para facilitar a leitura.
    janela.fill((240, 240, 240))

    # Monta textos informativos da interface.
    texto_alvo = fonte.render(f"Capture: {frase_alvo}", True, (30, 30, 30))
    progresso = "".join(caracteres_para_coletar[:quantidade_coletada])
    texto_progresso = fonte_pequena.render(f"Progresso: {progresso}", True, (30, 30, 30))

    # Desenha os textos no topo da tela.
    janela.blit(texto_alvo, (25, 55))
    janela.blit(texto_progresso, (25, 88))

    # Desenha todas as letras ativas em queda.
    for letra_caindo in letras_caindo:
        imagem = imagens_letras.get(letra_caindo["caractere"])
        if imagem:
            janela.blit(imagem, (letra_caindo["x"], letra_caindo["y"]))

    # Desenha o retangulo do jogador 
    pygame.draw.rect(janela, (50, 120, 220), retangulo_jogador)

    # Quando completar a frase, mostra mensagem e permite reiniciar a rodada.
    if quantidade_coletada >= len(caracteres_para_coletar):

        mensagem = fonte.render("Frase completa! Pressione R para nova frase.", True, (0, 120, 0))
        janela.blit(mensagem, (25, 125))

        if not som_vitoria_tocado:
            som_vitoria.play()
            som_vitoria_tocado = True

        if teclas[pygame.K_r]:
            frase_alvo = random.choice(FRASES)
            caracteres_para_coletar = list(frase_alvo)
            quantidade_coletada = 0
            som_vitoria_tocado = False
            letras_caindo.clear()

    # Atualiza a tela para apresentar o frame desenhado.
    pygame.display.update()

# Encerra o Pygame ao sair do loop principal.
pygame.quit()
