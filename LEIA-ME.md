# Exilinho

Guia independente para quem está começando em Path of Exile 2. Feito de jogador para jogador, com apoio de inteligência artificial na organização, na escrita e na programação.

## Como usar

Para deixar o projeto online, siga [Publicar na Vercel](README.md). A caixa de sugestões da Vercel usa Blob privado. O servidor Python descrito neste arquivo serve para uso local e tem uma caixa separada.

Para ler o guia sem internet, abra `index.html` no navegador. O progresso fica no navegador. A versão aberta como arquivo permite copiar ou baixar um texto de sugestão, mas não consegue entregá-lo ao projeto.

## Por onde começar

Para decidir onde criar seu personagem, abra **Qual modo jogar?**. Você pode conferir as dicas sem salvar. Se escolher **Usar no guia**, as dicas se adaptam ao modo salvo.

Na primeira visita, escolha **Campanha**, **Atlas** ou **Primeiros passos**. Depois, selecione sua classe. Você pode criar um personagem ou continuar só com a classe. Use **Primeiros passos** para seguir nove lições, cada uma com três tarefas. Se você já está no Atlas, pode ir direto para **Primeiro mapa** e revisar os bônus ainda pendentes.

- **Na campanha**, confira o objetivo de agora, o bônus da área e o caminho para a próxima parada. Marque a recompensa quando tiver recebido o efeito no jogo.
- **Em Ajuda → Abas do baú**, comece pelas quatro abas gratuitas e ative as afinidades. Compare as opções e marque as que já possui. Os preços são estimativas. As marcações ficam neste navegador e valem para todos os personagens.
- **Em Ajuda → Ascendências**, compare as opções da sua classe e as builds disponíveis. Em **Pontos e provas**, registre o total que já ganhou, incluindo os pontos gastos. Com 2 pontos, informe qual prova concluiu primeiro. Consulte a 3ª ou a 4ª etapa a qualquer momento para comparar chaves, chefes e riscos das duas rotas. Somente o registro de pontos e da primeira prova altera o progresso de ascendência.
- **Na leitura**, toque nos termos sublinhados para ver o significado e um exemplo. O marcador salva o termo no glossário do perfil ativo. A lupa e a tecla `/` buscam termos, áreas, chefes, mecânicas, moedas e builds.
- **Em Comparar itens**, escolha o tipo de peça e preencha os atributos ou use o exemplo. O DPS físico considera apenas a arma. As ferramentas de Spirit e de rendimento por hora ficam nas lições de gemas e de farm.
- **Em Builds**, procure uma habilidade, uma classe ou palavras como “fácil” e “investimento baixo”. A dificuldade e o investimento são estimativas para começar a fase indicada. Os preços variam por liga. A referência de conteúdo do guia é a versão 1.0 de PoE 2.

## Como levar o progresso

Em **Meu personagem**, escolha **Exportar progresso** para guardar um arquivo JSON do perfil ativo. Faça isso antes de limpar o navegador ou trocar de aparelho. No destino, escolha **Importar progresso**, selecione o arquivo, confira os dados e dê um nome à cópia. Os perfis existentes permanecem intactos. Repita a operação para cada personagem que quiser levar.

O arquivo inclui o nome do personagem, as escolhas, as marcações da campanha e do Atlas, os favoritos e as lições. Guarde-o em local privado. As entradas temporárias dos simuladores e o rascunho de sugestões ficam de fora. A transferência é manual. O site não acessa a conta do jogo nem sincroniza os dispositivos.

## Como testar o servidor

Para testar o formulário com a caixa privada, use Python 3.10 ou superior. Dentro da pasta `guia`, execute o comando abaixo.

```sh
python3 servidor.py
```

Abra [Comunidade](http://127.0.0.1:3000/#sobre) ou [Sugestões da comunidade](http://127.0.0.1:3000/#sugestoes) no mesmo computador. Para usar outra porta, acrescente `--porta 3100` ao comando e troque 3000 por 3100 no endereço.

## Como ler as sugestões

A pasta privada `caixa-trilha` fica ao lado da pasta `guia`. Use a opção `--caixa` para escolher outro local privado com permissão de escrita.

- Abra `caixa-trilha/caixa.html` no computador do servidor. Reabra ou atualize o arquivo após novos envios. A busca aceita texto, categoria, área ou protocolo.
- O registro principal fica em `caixa-trilha/sugestoes.sqlite3`. Para fazer uma cópia de segurança simples, pare o servidor e copie esse arquivo. O servidor recria o relatório a partir do banco ao iniciar.
- Mantenha a pasta privada fora das pastas públicas e das cópias do site distribuídas aos jogadores. A API só recebe mensagens e informa a disponibilidade do formulário. Ela não oferece uma rota de leitura das sugestões.

O navegador conserva o rascunho na aba, quando o armazenamento de sessão está disponível. A pessoa recebe um protocolo após a confirmação de gravação. O servidor guarda categoria, área, texto, data em UTC, identificador aleatório do envio e protocolo. Não exige cadastro nem coleta automaticamente dados do personagem. Evite escrever dados pessoais na mensagem.

## Uso pela comunidade

O servidor incluído se destina à prévia e a testes. Cada instalação tem sua própria caixa. Para todos enviarem ao mesmo projeto, disponibilize uma única instalação com armazenamento persistente, HTTPS, controle de abuso e cópias de segurança. Mantenha a página e `/api/sugestoes` na mesma origem. Uma hospedagem apenas de arquivos estáticos não grava sugestões. O limite básico desta versão é de 60 sugestões novas por minuto no total.

## Identidade visual

O cabeçalho traz o Exilinho com um broto no capuz. Ele aparece lendo o guia nas dicas de cada tela. O logotipo vetorial está em `exilinho.svg` e o ícone da aba em `emblema.svg`. Os dois também estão incorporados ao HTML para uso offline. Os títulos usam Texturina e os textos usam Exo 2. As duas famílias estão incluídas no HTML em formato WOFF2, com as licenças SIL Open Font License 1.1.

O nome das chaves de progresso no navegador e a pasta de sugestões foram mantidos para preservar os dados das versões anteriores.
