CREATE DATABASE IF NOT EXISTS streamvision_db;
USE streamvision_db;
-- Tabelas
CREATE TABLE Usuarios (
id_usuario INT AUTO_INCREMENT PRIMARY KEY,
nome VARCHAR(100),
pais VARCHAR(50)
);
CREATE TABLE Conteudos (
id_conteudo INT AUTO_INCREMENT PRIMARY KEY,
titulo VARCHAR(100),
genero VARCHAR(50),
duracao_minutos INT
);
CREATE TABLE Visualizacoes (
id_view INT AUTO_INCREMENT PRIMARY KEY,
id_usuario INT,
id_conteudo INT,
data_view DATE,
minutos_assistidos INT,
FOREIGN KEY (id_usuario) REFERENCES Usuarios(id_usuario),
FOREIGN KEY (id_conteudo) REFERENCES Conteudos(id_conteudo)
);
-- Carga de Dados (Simulada)
INSERT INTO Usuarios (nome, pais) VALUES
('Ana Souza', 'Brasil'), ('Bruno Lima', 'Portugal'),
('John Doe', 'EUA'), ('Maria Silva', 'Brasil'), ('Carlos Reis', 'Portugal');
INSERT INTO Conteudos (titulo, genero, duracao_minutos) VALUES
('O Resgate', 'Ação', 120), ('Rir Demais', 'Comédia', 90),
('Interestelar', 'Sci-Fi', 160), ('Titanic', 'Romance', 190),
('Velozes 10', 'Ação', 130);
-- Histórico (Misturado)
INSERT INTO Visualizacoes (id_usuario, id_conteudo, data_view, minutos_assistidos)
VALUES
(1, 1, '2024-11-01', 120), (1, 3, '2024-11-02', 160), (1, 5, '2024-11-03', 130),
(2, 2, '2024-11-01', 45), (2, 4, '2024-11-05', 190),
(3, 1, '2024-11-02', 100), (3, 5, '2024-11-06', 130),
(4, 3, '2024-11-01', 160), (4, 1, '2024-11-04', 120), (4, 5, '2024-11-07', 130),
(5, 2, '2024-11-03', 90), (5, 4, '2024-11-08', 50);