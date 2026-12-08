
-- CREATE DATABASE "voluntariadoComunitario";

-- Limpeza opcional para recriar as tabelas do zero
DROP TABLE IF EXISTS participacoes CASCADE;
DROP TABLE IF EXISTS inscricoes CASCADE;
DROP TABLE IF EXISTS oportunidades CASCADE;
DROP TABLE IF EXISTS organizacoes CASCADE;
DROP TABLE IF EXISTS voluntarios CASCADE;

-- 1. Tabela de Voluntários (RF01 / RN01)
CREATE TABLE voluntarios (
    id SERIAL PRIMARY KEY,
    nome_completo VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    telefone VARCHAR(20),
    senha_hash VARCHAR(255) NOT NULL
);

-- 2. Tabela de Organizações Parceiras (RF02 / RN02)
CREATE TABLE organizacoes (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    descricao TEXT,
    email_contato VARCHAR(150) UNIQUE NOT NULL,
    telefone VARCHAR(20),
    identificacao_institucional VARCHAR(30) UNIQUE,
    senha_hash VARCHAR(255) NOT NULL
);

-- 3. Tabela de Oportunidades de Voluntariado (RF03 / RN03, RN04, RN05)
CREATE TABLE oportunidades (
    id SERIAL PRIMARY KEY,
    organizacao_id INTEGER NOT NULL REFERENCES organizacoes(id) ON DELETE CASCADE,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    tipo_atividade VARCHAR(80) NOT NULL,
    local VARCHAR(150) NOT NULL,
    data_atividade DATE NOT NULL,
    horario TIME NOT NULL,
    vagas_totais INTEGER NOT NULL CHECK (vagas_totais > 0),
    status VARCHAR(20) NOT NULL DEFAULT 'ABERTA' CHECK (status IN ('ABERTA', 'ENCERRADA'))
);

-- 4. Tabela de Inscrições (RF04 / RN06, RN07, RN10, RN14)
CREATE TABLE inscricoes (
    id SERIAL PRIMARY KEY,
    voluntario_id INTEGER NOT NULL REFERENCES voluntarios(id) ON DELETE CASCADE,
    oportunidade_id INTEGER NOT NULL REFERENCES oportunidades(id) ON DELETE CASCADE,
    data_inscricao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'ATIVA' CHECK (status IN ('ATIVA', 'APROVADA', 'RECUSADA', 'CANCELADA'))
);

-- Índice único parcial: impede mais de uma inscrição ativa/aprovada do mesmo voluntário na mesma vaga (RN07)
CREATE UNIQUE INDEX uq_inscricao_ativa_voluntario_oportunidade
ON inscricoes (voluntario_id, oportunidade_id)
WHERE status IN ('ATIVA', 'APROVADA');

-- 5. Tabela de Participações (RF05 / RN15, RN16)
CREATE TABLE participacoes (
    id SERIAL PRIMARY KEY,
    inscricao_id INTEGER UNIQUE NOT NULL REFERENCES inscricoes(id) ON DELETE CASCADE,
    data_atividade TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'CONCLUIDA' CHECK (status IN ('CONCLUIDA', 'PENDENTE')),
    horas_realizadas NUMERIC(5,2) NOT NULL DEFAULT 0.00 CHECK (horas_realizadas >= 0)
);