# Auditoria de Conformidade — Grupo 1 (Infraestrutura de Rede)

**Projeto:** NEXUS ARENA  
**Equipa Auditada:** Grupo 1 (Infraestrutura de Rede Física / Switch)  
**Auditoria:** Grupo 4 — Auditoria e Conformidade (Érica Freitas)  
**Referenciais Normativos:** ISO/IEC 27001:2022 (Anexo A) e Regulamento (UE) 2016/679 (RGPD)  
**Estado Documental:** Configuração definitiva única do switch confirmada pelo Grupo 1 (sem versão endurecida prevista).

---

## Tabela de Achados e Conformidade — Camada de Rede

| ID | Achado de Auditoria (Grupo 1 — Rede) | Evidência / Estado Confirmado | Norma Afetada | Severidade | Classificação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AUD-R01** | Ausência de ACLs para isolamento da VLAN ATTACK | Configuração definitiva única do switch sem regras de filtragem personalizadas | ISO/IEC 27001:2022 A.8.22 | Crítica | Não Conforme |
| **AUD-R02** | Coabitação das versões vulnerável e segura do site na mesma rede | Segmento único com separação apenas por IP (risco de movimento lateral) | ISO/IEC 27001:2022 A.8.22 | Alta | Não Conforme |
| **AUD-R03** | Dessincronização horária do switch | NTP em stratum 16 (relógio não sincronizado em UTC) | ISO/IEC 27001:2022 A.8.17; RGPD Art. 33.º | Alta | Não Conforme |
| **AUD-R04** | Configuração inválida de destino Syslog | Endereços de rede `.0` configurados como destino de logs | ISO/IEC 27001:2022 A.8.15 | Média/Alta | Não Conforme |
| **AUD-R05** | Estado de interligação e espelhamento de tráfego (SPAN) | Interfaces down/down nas capturas iniciais; `show monitor` por confirmar em produção | ISO/IEC 27001:2022 A.8.15 | Média | Em Verificação |