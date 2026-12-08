-- 1. Povoando Voluntários (senhas fictícias em formato hash SHA-256)
INSERT INTO voluntarios (nome_completo, email, telefone, senha_hash) VALUES
('Crislaynne Ferreira Bento da Silva', 'crislaynne@alu.ufc.br', '(88) 99911-0001', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'),
('Eduarda Libanio de Sousa', 'eduarda@alu.ufc.br', '(88) 99911-0002', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'),
('Geovana Evyla Castro Veras', 'geovana@alu.ufc.br', '(88) 99911-0003', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'),
('Mateus Valentim Vieira Furtado', 'mateus@alu.ufc.br', '(88) 99911-0004', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'),
('Ana Clara Bezerra', 'anaclara.quixada@gmail.com', '(88) 99822-3344', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3');

-- 2. Povoando Organizações Parceiras de Quixadá
INSERT INTO organizacoes (nome, descricao, email_contato, telefone, identificacao_institucional, senha_hash) VALUES
('Instituto Sertão Solidário', 'Associação comunitária voltada à arrecadação e distribuição de cestas básicas e apoio a famílias em vulnerabilidade em Quixadá.', 'contato@sertaosolidario.org.br', '(88) 3412-1010', '12.345.678/0001-90', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'),
('Coletivo Verde Monólitos', 'Grupo ambiental dedicado à preservação dos monólitos, trilhas ecológicas e arborização urbana em Quixadá.', 'verde.monolitos@gmail.com', '(88) 99744-5566', '98.765.432/0001-10', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'),
('Projeto Educa Quixadá', 'Iniciativa social de reforço escolar, inclusão digital e oficinas de leitura para jovens da rede pública.', 'educaquixada@org.br', '(88) 99633-7788', NULL, 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3');

-- 3. Povoando Oportunidades de Voluntariado
INSERT INTO oportunidades (organizacao_id, titulo, descricao, tipo_atividade, local, data_atividade, horario, vagas_totais, status) VALUES
(1, 'Mutirão de Montagem de Cestas Básicas', 'Triagem de alimentos não perecíveis e montagem de 200 cestas básicas para famílias do bairro Campo Velho.', 'Assistência Social', 'Galpão Comunitário - Campo Velho, Quixadá', '2026-12-15', '08:00:00', 10, 'ABERTA'),
(2, 'Reflorestamento e Limpeza na Pedra da Galinha Choca', 'Coleta de resíduos sólidos e plantio de mudas nativas da caatinga nas trilhas de acesso.', 'Meio Ambiente', 'Monumento Natural Os Monólitos - Quixadá', '2026-12-18', '06:30:00', 15, 'ABERTA'),
(3, 'Oficina de Informática Básica para Idosos', 'Acompanhamento individual para ensinar uso de smartphone, aplicativos bancários e segurança digital.', 'Educação', 'Biblioteca Municipal de Quixadá - Centro', '2026-12-20', '14:00:00', 5, 'ABERTA'),
(1, 'Campanha Natal Sem Fome - Entrega de Brinquedos', 'Ação já realizada de distribuição de brinquedos e lanches para crianças da comunidade.', 'Assistência Social', 'Praça José de Barros - Centro, Quixadá', '2026-11-30', '09:00:00', 8, 'ENCERRADA');

-- 4. Povoando Inscrições (cobrindo todos os status: ATIVA, APROVADA, CANCELADA, RECUSADA)
INSERT INTO inscricoes (voluntario_id, oportunidade_id, data_inscricao, status) VALUES
(1, 1, '2026-12-01 10:15:00', 'APROVADA'),
(2, 1, '2026-12-01 11:30:00', 'ATIVA'),
(3, 2, '2026-12-02 09:00:00', 'APROVADA'),
(4, 3, '2026-12-03 16:45:00', 'CANCELADA'),
(5, 3, '2026-12-04 08:20:00', 'RECUSADA'),
(1, 4, '2026-11-20 14:00:00', 'APROVADA'),
(2, 4, '2026-11-21 15:10:00', 'APROVADA');

-- 5. Povoando Participações (vinculadas às inscrições aprovadas)
INSERT INTO participacoes (inscricao_id, data_atividade, status, horas_realizadas) VALUES
(6, '2026-11-30 13:00:00', 'CONCLUIDA', 4.00),
(7, '2026-11-30 13:00:00', 'CONCLUIDA', 4.00),
(1, '2026-12-15 12:00:00', 'PENDENTE', 0.00);