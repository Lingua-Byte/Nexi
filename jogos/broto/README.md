# Broto na ilha

Jogo 3D curto feito com o pacote `blender-skills/`: o personagem e a ilha foram **modelados, montados e
animados no Blender por script**, e o jogo roda no navegador (three.js), inclusive no celular.

![poses do Broto](broto-poses.jpg)

- **Broto** (`blender/personagem.py`): semente com um broto na cabeça; esqueleto de 7 ossos;
  animações Parado, Andar, Correr, Pular e Acenar.
- **Ilha** (`blender/cenario.py`): ilha flutuante com árvores, pedras, cogumelos, flores, tocos para subir
  e 14 sementes douradas. Obstáculos e tocos levam o raio/altura como propriedade extra do glTF.
- **Jogo** (`web/index.html`): andar, correr, pular, acenar; joystick e botões no celular; câmera que
  desvia das copas; contador, tempo e recorde.

## Refazer

```bash
export BLENDER=/caminho/do/blender      # 4.2 LTS ou mais novo
bash blender-skills/scripts/blender.sh jogos/broto/blender/personagem.py
bash blender-skills/scripts/blender.sh jogos/broto/blender/cenario.py
```

Gera `web/*.glb` (para Godot, Unity etc.), `web/*.json` (o mesmo modelo em glTF de texto, que o jogo carrega)
e fotos de conferência em `render/` (fora do git). Para jogar localmente: `python3 -m http.server -d jogos/broto/web`.
