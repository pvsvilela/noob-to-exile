# Exilinho

Guia de Path of Exile 2 para iniciantes. Na primeira visita, o jogador escolhe o caminho e a classe. As dicas, o glossário, o comparador e as marcações de progresso funcionam sem cadastro.

## Do GitHub para a Vercel

1. Extraia o ZIP no computador. Abra a pasta onde estão `index.html`, `package.json` e `vercel.json`.
2. Crie um [repositório no GitHub](https://github.com/new). Pode usar o nome `exilinho`. Deixe o repositório vazio, sem criar um README automático.
3. Clique em **uploading an existing file**. Se o repositório já tiver arquivos, use **Add file → Upload files**. Arraste o conteúdo extraído, incluindo as pastas `api` e `tests`. Confira que `api/sugestoes.js` aparece dentro de `api` e que `index.html` está na raiz. Envie os arquivos descompactados e clique em **Commit changes**.
4. Abra [New Project na Vercel](https://vercel.com/new), conecte sua conta do GitHub e clique em **Import** ao lado do repositório.
5. Deixe **Root Directory** na raiz (`./`). Se o painel pedir **Framework Preset**, selecione **Other**. Clique em **Deploy** e abra o endereço gerado.

O arquivo `vercel.json` já define a instalação, a compilação e a pasta de saída. A Vercel usa Node.js 24 e publica a função `/api/sugestoes` junto com o site. O guia pode ser publicado sem configurar credenciais.

Depois da conexão, cada envio para a branch de produção, normalmente `main`, inicia uma nova publicação. Para atualizar, salve os arquivos alterados nos mesmos caminhos e confirme as mudanças no GitHub.

## Exilinho 1.1 · Modos de jogo

Em **Qual modo jogar?** no início, **Ajuda → Modos de jogo** ou `#modos`, compare as oito combinações de liga temporária ou Standard, Trade ou SSF e Softcore ou Hardcore. A consulta funciona antes de escolher uma classe. **Usar no guia** salva a preferência local do perfil. O site não acessa a conta do jogo.

O modo salvo acompanha a exportação do personagem. Arquivos anteriores continuam funcionando. Em SSF, duas lições de Primeiros passos ensinam obtenção de recursos e farm sem comércio. O guia mantém as marcações das lições de Trade e SSF separadas e recomenda a organização solo do baú. Para trocar de modo no guia, escolha outra combinação e salve de novo.

A versão do guia é 1.1. A referência de jogo é PoE 2 1.0, com Conquerors of Wraeclast como exemplo de liga temporária. Não há detecção automática de temporada. Ao mudar de liga, revise as [notas oficiais](https://pathofexile2.com/community/post/683), a [Wiki de ligas](https://www.poe2wiki.net/wiki/League) e as [regras de morte](https://www.poe2wiki.net/wiki/Character_death).

## Abas do baú

Abra **Ajuda → Abas do baú** (`#stash`). Em **Organizar grátis**, veja um exemplo com as quatro abas iniciais e como ativar afinidades. Em **Ordem de compra**, escolha campanha, Atlas, vendas ou solo sem trocas. Marque **Já tenho** para adaptar a próxima sugestão. Essas marcações ficam no navegador, são compartilhadas pelos personagens e ficam fora da exportação individual.

Em **Todas as abas**, procure pelo nome de uma aba ou item em inglês ou português. Os preços normais e promocionais são referências da [Wiki de PoE 2](https://www.poe2wiki.net/wiki/Stash). Confira o preço e a disponibilidade na loja do jogo. O guia não acessa a conta nem faz compras.

## Guia de ascendências

Abra **Ajuda → Ascendências** ou use o atalho na tela inicial depois de escolher a classe. Em **Qual escolher?**, compare os estilos de jogo, confira as passivas na Wiki e veja as builds que já estão no catálogo. Consultar outra classe preserva o personagem ativo.

Em **Pontos e provas**, informe o total recebido no jogo, incluindo os pontos já gastos. Com 2 pontos, indique a primeira prova concluída. Consulte qualquer uma das quatro etapas sem alterar esse registro. Na 3ª (`#ascendencias/provas/3`) e na 4ª (`#ascendencias/provas/4`), indique se tem relíquias, se perde muita honra ou se já reuniu os três destinos para comparar as rotas. O guia mostra onde obter as chaves e como chegar aos chefes.

O registro é manual, separado por perfil e classe. Ele acompanha a exportação do progresso. O guia segue as regras da versão 1.0 e usa a [Wiki de PoE 2](https://www.poe2wiki.net/wiki/Ascension_Trials) e o [PoE2DB](https://poe2db.tw/us/Ascendancy_class) como referências. Confira o aviso da chave no jogo antes de usá-la.

## Ativar as sugestões da comunidade

Sem armazenamento, o visitante pode escrever, copiar ou baixar a sugestão. O guia não confirma entregas nesse modo.

1. No painel da Vercel, abra **Storage** e crie um **Blob** com acesso **Private**. Conecte-o ao projeto e ative a conexão para **Production**. Mantenha os nomes padrão das variáveis.
2. Confira se a conexão forneceu `BLOB_READ_WRITE_TOKEN` ou o identificador `BLOB_STORE_ID` com acesso via OIDC. Mantenha as credenciais apenas no ambiente da Vercel.
3. Faça **Redeploy** e abra **Comunidade → Enviar sugestão**. Envie uma mensagem de teste e anote o protocolo.
4. Abra o armazenamento privado na Vercel. Em `sugestoes/`, procure o arquivo JSON que começa com o protocolo. Cada sugestão traz o texto, a categoria, a área, a data em UTC e os identificadores. Os dados do personagem permanecem no navegador.

O endereço `/api/sugestoes` informa a disponibilidade e recebe mensagens. A leitura das sugestões fica restrita ao armazenamento privado. O limite básico de 60 tentativas de gravação por minuto vale por instância. Para limitar tráfego de todo o projeto, configure regras no Firewall da Vercel. Confira as cotas e os custos do seu plano de armazenamento antes de divulgar o site.

## Conferir a primeira visita

Abra o endereço principal em uma janela anônima. Escolha **Campanha**, **Atlas** ou **Primeiros passos**. Selecione uma classe e continue. Criar um personagem é opcional. As próximas visitas no mesmo navegador passam direto ao guia.

O progresso é local a cada endereço. Para levar um personagem da prévia para a URL definitiva, use **Meu personagem → Exportar progresso** na origem. Na primeira tela do novo endereço, escolha **Importar progresso** e abra o arquivo JSON. A importação cria uma cópia. Arquivos de progresso das versões anteriores também são aceitos. Para atualizar um projeto já publicado, mantenha o endereço atual e inclua os arquivos de marca `exilinho.svg` e `emblema.svg` na raiz.

## Testes locais

Com Node.js 24, execute `npm ci`, `npm test` e `npm run build`. Os testes da API usam armazenamento simulado. Para testar apenas a interface, abra `index.html` no navegador. O guia funciona offline, exceto pelas referências externas e pelo envio de sugestões.
