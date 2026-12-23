# WatchDog · Histórico de disponibilidade HTTP

Fork de [indiser/WatchDog](https://github.com/indiser/WatchDog) mantido por [Gabriel Muniz Dorotea](https://github.com/munizcodes). O projeto original é de **indiser**, sob [licença MIT](LICENSE). A implementação das alterações deste fork contou com auxílio do Codex.

[Comparar código com a base original](https://github.com/munizcodes/WatchDog/compare/0941b34ad81233eff00f0d7db877da32cc91349c...main) · [Documentação original](UPSTREAM.md) · [Histórico dos commits](https://github.com/munizcodes/WatchDog/commits/main/)

## O que mudou

O WatchDog original já agendava requisições HTTP com Celery e Redis. O campo last_pinged_at marcava o envio da tarefa à fila. Como saber se o site realmente respondeu?

| Área | Base de indiser | Alterações deste fork |
|---|---|---|
| Execução | Flask, Redis, Celery e configuração externa de banco | [PostgreSQL local com volume persistente](https://github.com/munizcodes/WatchDog/commit/f53c1ab), painel restrito a 127.0.0.1 e sem túnel público |
| Medição | Código HTTP nos logs | [Tabela de medições e API autenticada](https://github.com/munizcodes/WatchDog/commit/1fdc960) com horário UTC, código HTTP e tempo até os cabeçalhos |
| Painel | Cadastro, pausa e agendamento | [Histórico expansível](https://github.com/munizcodes/WatchDog/commit/d48b841) com atualização a cada 15 segundos e contagem de sucessos |
| Verificação | — | [Testes automatizados](https://github.com/munizcodes/WatchDog/commit/840a2e6) com banco isolado e respostas simuladas |

## Rodar no Windows

Com Docker Desktop em modo Linux, abra o PowerShell nesta pasta e execute:

~~~powershell
./iniciar.ps1
~~~

Abra [o painel local](http://127.0.0.1:5080). Na primeira execução o script gera o arquivo local .env. Use ADMIN_USER e ADMIN_PASS para acessar o painel. Mantenha esse arquivo privado e guarde a senha do banco enquanto usar o volume.

## Demonstração em dois minutos

1. Cadastre http://web:5000/health com intervalo de 1 minuto. Esse endereço pertence à rede interna do Docker e verifica o Flask e uma consulta ao banco.
2. Aguarde a virada do minuto e a atualização da tela. Expanda o endereço em **Histórico HTTP** para ver a hora, o código 200 e a duração.
3. Para simular uma falha sem desligar o sistema, cadastre http://web:5000/exemplo-inexistente e observe o código 404. Remova o endereço de teste ao terminar.
4. Consulte [o histórico do alvo 1 em JSON](http://127.0.0.1:5080/api/targets/1/history), ajustando o ID se necessário.

~~~powershell
Get-Content test_history.py -Raw | docker compose exec -T web python -
docker compose stop
docker compose start
~~~

## Como interpretar

Cada ciclo faz uma tentativa, sem seguir redirecionamentos ou repetir falhas. HTTP 200 a 399 conta como sucesso. Erros de conexão e timeout ficam com status nulo. A duração usa relógio monotônico. A proporção considera até 100 verificações recentes, sem estimar minutos de indisponibilidade. O banco mantém os registros até a exclusão do alvo.

Uso local, para serviços autorizados. É um monitor HTTP/HTTPS, sem ping ICMP. O painel usa recursos externos de estilo e HTMX. Não publique o servidor de desenvolvimento na internet.
