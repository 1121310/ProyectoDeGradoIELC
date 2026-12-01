# Proyecto de grado de Electrónica: fuente LaTeX

Fuente: `ProyectoGrado_Electronica_Overleaf.zip` en la carpeta TESIS_IELE (última modificación del archivo: 16 nov 2026). Si en Overleaf hay una versión más reciente, usar esa.

Figuras del proyecto (carpeta `figuras/`):
- `comparacion.png`
- `esquema_fusion.png`
- `fig2_intervalo_adquisicion.png`
- `fig3_indice_inicial.png`
- `fig4_curvas_loss_accuracy.png`
- `fig5_matriz_confusion.png`
- `mapa_evidencia.png`
- `ranking_ied.png`
- `unifilar_subestacion.png`

Todo el documento está en un solo archivo, `main.tex`:

````latex
% =====================================================================
%  PLANTILLA - PROYECTO FIN DE CARRERA
%  Universidad de los Andes - Depto. de Ingeniería Eléctrica y Electrónica
%  Compilar con pdfLaTeX (Overleaf: Menú > Compiler > pdfLaTeX)
% =====================================================================
\documentclass[11pt,letterpaper]{article}

% ---------------------- Idioma y codificación ------------------------
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[spanish,es-tabla,es-nodecimaldot]{babel}

% ---------------------- Fuente (tipo Times New Roman) ----------------
\usepackage{mathptmx}

% ---------------------- Márgenes ------------------------------------
\usepackage[left=3cm,right=3cm,top=3.2cm,bottom=2.5cm,headheight=40pt,headsep=18pt]{geometry}

% ---------------------- Paquetes generales ---------------------------
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{float}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{array}
\usepackage{subcaption}
\usepackage{siunitx}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{tocloft}
\usepackage{caption}
\usepackage[hidelinks]{hyperref}
\usepackage{url}
\urlstyle{same}

% ---------------------- Párrafos -------------------------------------
\setlength{\parindent}{0.4em}     % sangría corta como en el ejemplo
\setlength{\parskip}{6pt}
\renewcommand{\baselinestretch}{1.05}

% =====================================================================
%  DATOS DEL PROYECTO  (llenar aquí)
% =====================================================================
\newcommand{\NumTesis}{}                 % Nº de tesis
\newcommand{\TituloProyecto}{Identificación de eventos de operación, fallas eléctricas y ciberataques en subestaciones digitales a partir de mensajes GOOSE de múltiples IED con redes LSTM}
\newcommand{\TituloObtener}{INGENIERO ELECTRÓNICO}
\newcommand{\Autor}{Jaime Alfonso Rueda Pérez}
\newcommand{\FechaSustentacion}{ 10 de diciembre del 2026}
\newcommand{\Jurado}{}
\newcommand{\Asesor}{Felipe Forero Rodríguez, Profesor Asociado, Universidad de los Andes}


% ---------------------- Encabezado -----------------------------------
% Título a la derecha + línea vertical + número de página, y línea abajo
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{1pt}
\fancyhead[R]{%
  \begin{tabular}{@{}>{\raggedleft\arraybackslash}p{0.78\textwidth}|>{\raggedright\arraybackslash}p{0.06\textwidth}@{}}
    \large \TituloProyecto & \Large\textbf{\thepage}
  \end{tabular}}
\fancypagestyle{plain}{%   páginas que inician con \section* o TOC
  \fancyhf{}
  \fancyhead[R]{%
    \begin{tabular}{@{}>{\raggedleft\arraybackslash}p{0.78\textwidth}|>{\raggedright\arraybackslash}p{0.06\textwidth}@{}}
      \large \TituloProyecto & \Large\textbf{\thepage}
    \end{tabular}}
  \renewcommand{\headrulewidth}{1pt}}

% ---------------------- Títulos de secciones -------------------------
\titleformat{\section}{\normalfont\large\bfseries}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalfont\normalsize\bfseries}{\thesubsection}{1.2em}{}
\titleformat{\subsubsection}{\normalfont\normalsize\bfseries}{\thesubsubsection}{1.6em}{}
\titlespacing*{\section}{0pt}{14pt}{8pt}
\titlespacing*{\subsection}{0pt}{12pt}{6pt}
\titlespacing*{\subsubsection}{0pt}{10pt}{4pt}

% ---------------------- Tabla de contenido ---------------------------
\addto\captionsspanish{\renewcommand{\contentsname}{Contenido}}
\renewcommand{\cfttoctitlefont}{\normalsize\bfseries}
\renewcommand{\cftaftertoctitle}{}
\setlength{\cftbeforetoctitleskip}{0pt}
\setlength{\cftaftertoctitleskip}{4pt}
\renewcommand{\cftsecfont}{\normalfont}
\renewcommand{\cftsecpagefont}{\normalfont}
\renewcommand{\cftsecleader}{\cftdotfill{\cftdotsep}}
\setlength{\cftbeforesecskip}{2pt}
\setcounter{tocdepth}{3}

% ---------------------- Leyendas de figuras y tablas -----------------
\definecolor{azulcaption}{RGB}{68,84,106}
\captionsetup{font={footnotesize,it,color=azulcaption},labelsep=colon,
              justification=centering}

% =====================================================================
\begin{document}

% =====================================================================
%  PORTADA
% =====================================================================
\begin{titlepage}
  \thispagestyle{empty}
  \noindent\underline{Nº tesis}: \NumTesis

  \vspace{1cm}
  \begin{center}
    {\bfseries PROYECTO DE GRADO}\\[0.6cm]
    Presentado a\\[0.6cm]
    {\bfseries LA UNIVERSIDAD DE LOS ANDES\\
     FACULTAD DE INGENIERÍA\\
     DEPARTAMENTO DE INGENIERÍA ELÉCTRICA Y ELECTRÓNICA}\\[1.6cm]
    Para obtener el título de\\[0.5cm]
    {\bfseries \TituloObtener}\\[1cm]
    por\\[0.5cm]
    {\bfseries\itshape \Autor}\\[1cm]

    \rule{\textwidth}{0.6pt}\\[0.3cm]
    \begin{minipage}{0.75\textwidth}\centering
      {\bfseries\itshape \TituloProyecto}
    \end{minipage}\\[0.2cm]
    \rule{\textwidth}{0.6pt}\\[0.8cm]

    Sustentado el día \FechaSustentacion{} frente al jurado: Gustavo Andrés Ramos López\\
    \Jurado

    \vspace{2cm}
    \underline{Asesores}
  \end{center}

  \vspace{0.4cm}
  \noindent
  \begin{tabular}{@{}l@{\hspace{0.6em}}p{2.6cm}p{0.68\textwidth}@{}}
    - & \textit{Asesor}:   & \Asesor \\
  \end{tabular}
\end{titlepage}

% =====================================================================
%  TABLA DE CONTENIDO
% =====================================================================
\setcounter{page}{2}
\tableofcontents

% Si las necesita, descomente:
% \listoffigures
% \listoftables
% \clearpage

% =====================================================================
%  1. INTRODUCCIÓN
% =====================================================================
\newpage
\section{INTRODUCCIÓN}
% Contexto del problema, motivación, qué se hizo y aporte del trabajo.

La digitalización de las subestaciones eléctricas reemplazó el cableado de cobre entre equipos de protección y control por una red Ethernet en la que la información viaja como paquetes definidos por la familia de normas IEC~61850~\cite{iec61850_8_1,aftab2020}. En una subestación digital, los dispositivos electrónicos inteligentes (IED, por sus siglas en inglés) publican sus mediciones, alarmas y órdenes de disparo mediante mensajes GOOSE (\textit{Generic Object-Oriented Substation Event}) y reciben las formas de onda de corriente y tensión como \textit{Sampled Values}. Este esquema reduce costos de instalación y permite la interoperabilidad entre fabricantes~\cite{aftab2020}, y además deja disponible, en un solo medio físico, un registro continuo de lo que ocurre en toda la subestación.

Esa disponibilidad de datos tiene dos consecuencias opuestas. Por un lado, hace posible clasificar de forma automática los eventos de la subestación a partir del tráfico de red. Por otro, expone las funciones de protección a ciberataques: los mensajes GOOSE se transmiten en multidifusión, directamente sobre la capa de enlace y, en la práctica, sin autenticación ni cifrado, de modo que un equipo conectado a la red puede capturarlos, modificarlos y reinyectarlos~\cite{hoyos2012,reda2021,hussain2020}. Un mensaje falsificado puede abrir un interruptor o impedir que una protección actúe, y desde el punto de vista del operador sus efectos pueden confundirse con los de una falla eléctrica o incluso con la operación normal~\cite{abunassar2024,pacheco}. Distinguir entre operación normal, perturbación eléctrica y ciberataque es, por tanto, un problema de clasificación con implicaciones directas sobre la confiabilidad del sistema.

En este contexto, Pacheco \textit{et al.}~\cite{pacheco} propusieron en la Universidad de los Andes dos clasificadores basados en redes \textit{Long Short-Term Memory} (LSTM). El primero, que es el punto de partida de este proyecto, clasifica eventos en tres categorías (operación normal, falla eléctrica y ciberataque) a partir de los fasores de corriente y de los contadores \textit{stNum} y \textit{sqNum} extraídos de los paquetes GOOSE del dataset público de Biswas \textit{et al.}~\cite{biswas2019,datasetgit}. El modelo reporta 100\,\% de exactitud de validación cuando se analizan los primeros 700 paquetes de cada traza. El segundo clasificador, basado en \textit{Sampled Values} y en un montaje \textit{hardware-in-the-loop}, continúa la línea de Tovar Lozada \textit{et al.}~\cite{tovar2024} y no hace parte de este documento.

El clasificador GOOSE de~\cite{pacheco} es deliberadamente compacto. Usa 4 de los 18 IED de la subestación, trata la traza de cada IED como una muestra independiente, excluye dos de los cuatro tipos de ataque del dataset (denegación de servicio y ataque compuesto) y se valida sobre 6 muestras tomadas de una partición aleatoria de 29. Los propios autores señalan dos limitaciones: que el tamaño del conjunto de validación restringe la generalización estadística de los resultados, y que un evento puede afectar las señales de un único IED aunque las 18 trazas del escenario lleven la misma etiqueta. Como trabajo futuro plantean, precisamente, estudiar la correlación entre las respuestas de distintos IED de una misma subestación ante un mismo evento~\cite{pacheco}.

Este proyecto de grado retoma ese planteamiento. La pregunta que lo guía es si los IED que el modelo de referencia no considera aportan información relevante para distinguir operación normal, perturbaciones y ciberataques y, de ser así, cómo debe presentarse esa información a la red. Para responderla se desarrollaron cuatro etapas:

\begin{enumerate}[label=\arabic*.]
  \item Se implementó un decodificador propio de GOOSE que extrae, de las capturas de red del dataset, las mismas variables de~\cite{pacheco} para los 18 IED y los 14 escenarios.
  \item Se replicó el clasificador de referencia con su arquitectura y su protocolo de evaluación, y se reprodujeron su resultado de 100\,\% y sus figuras.
  \item Se construyó, sin entrenar ningún modelo, un \textit{mapa de evidencia} que identifica qué IED registran cada evento.
  \item Se propuso y evaluó un \textit{modelo extendido}, en el que la entrada de la red deja de ser la secuencia de paquetes de un IED y pasa a ser una rejilla temporal común en la que los canales de todos los IED se ubican lado a lado (Fig.~\ref{fig:esquema}). La red observa así la subestación completa en cada instante.
\end{enumerate}

\begin{figure}[H]
  \centering
  \includegraphics[width=\textwidth]{figuras/esquema_fusion}
  \caption{Entrada del modelo de referencia de~\cite{pacheco} (izquierda) y del modelo extendido propuesto (derecha). En el modelo extendido cada fila es un segundo de la captura y cada bloque de columnas es un IED. En negrita, dos de los IED usados en~\cite{pacheco}}
  \label{fig:esquema}
\end{figure}

Los aportes del trabajo son los siguientes. Primero, una réplica auditable del clasificador GOOSE de~\cite{pacheco}, que confirma el resultado publicado y muestra que depende de la partición aleatoria de los datos. Segundo, la evidencia de que los ataques del dataset dejan rastro en muy pocos IED y de que tres de los nueve escenarios de ataque no son observables desde los dos IED que el modelo de referencia usa para la clase de ataque. Tercero, un clasificador extendido que, evaluado con escenarios completos separados entre entrenamiento y prueba, eleva el macro-F1 de 0,63 a 0,76 y los eventos detectados de 8,0 a 11,6 (de 12) frente al mismo modelo restringido a los 4 IED de referencia. Cuarto, la identificación de un límite del dataset que explica las falsas alarmas restantes y que es relevante para cualquier trabajo posterior que lo utilice.

El documento se organiza así. La Sección~2 presenta los objetivos y el alcance. La Sección~3 reúne el marco teórico sobre IEC~61850, seguridad de GOOSE, redes LSTM y evaluación de clasificadores, e incluye la descripción del trabajo de referencia. La Sección~4 describe la metodología y la Sección~5 los resultados y su análisis. La Sección~6 presenta las conclusiones y el trabajo futuro.


% =====================================================================
%  2. OBJETIVOS
% =====================================================================
\newpage
\section{OBJETIVOS}

\subsection{Objetivo General}

Desarrollar un clasificador basado en redes LSTM que distinga eventos de operación normal, fallas eléctricas y ciberataques en una subestación digital IEC~61850 a partir de mensajes GOOSE, tomando como punto de partida el modelo de Pacheco \textit{et al.}~\cite{pacheco} y extendiéndolo para aprovechar la información de múltiples IED de la subestación.

\subsection{Objetivos Específicos}
\begin{enumerate}[label=\arabic*.]
  \item Implementar un procedimiento reproducible que extraiga, de las capturas de red del dataset público~\cite{biswas2019,datasetgit}, las variables GOOSE de cada IED: fasores de corriente, \textit{stNum} y \textit{sqNum}.
  \item Replicar el clasificador y el protocolo de evaluación de~\cite{pacheco} como línea base del proyecto.
  \item Determinar qué IED de la subestación registran cada perturbación y cada ciberataque, y extender el clasificador para que use la información de múltiples IED, incluidos los que la línea base no considera.
  \item Comparar el modelo extendido con la línea base mediante un protocolo que mida generalización, separando escenarios completos entre entrenamiento y prueba y repitiendo el entrenamiento con varias semillas.
\end{enumerate}

\subsection{Alcance y productos finales}

El trabajo se limita al tráfico GOOSE del dataset público de Biswas \textit{et al.}~\cite{biswas2019}, que proviene de una subestación simulada de 66/11~kV con 18 IED. No incluye \textit{Sampled Values}, montaje en laboratorio ni ejecución en tiempo real; esos temas corresponden al segundo clasificador de~\cite{pacheco} y se desarrollan en un proyecto de grado independiente. La arquitectura de la red se mantiene igual a la de la línea base en todos los experimentos, de modo que las diferencias de desempeño se puedan atribuir a los datos de entrada y a la forma de evaluarlos, y no a un cambio de modelo. No se evalúa el clasificador en otra subestación ni con tráfico real.

Los productos finales son:
\begin{itemize}
  \item Un decodificador de GOOSE en Python, con pruebas unitarias, que lee las capturas sin modificar el dataset fuente y genera una traza por cada par (escenario, IED).
  \item La réplica del clasificador de~\cite{pacheco}, con las figuras equivalentes a las del artículo y los barridos de intervalo de adquisición e índice inicial con varias semillas.
  \item El mapa de evidencia de los 14 escenarios en los 18 IED y su análisis de sensibilidad.
  \item El clasificador extendido y la batería de experimentos que lo compara con la línea base (conjuntos de IED, modo de combinación, representación y tamaño de ventana).
  \item Este documento.
\end{itemize}


% =====================================================================
%  3. MARCO TEÓRICO
% =====================================================================
\newpage
\section{MARCO TEÓRICO}

\subsection{Subestaciones digitales y la norma IEC~61850}

\subsubsection{Arquitectura de comunicaciones}

La norma IEC~61850 define un modelo de datos orientado a objetos y un conjunto de servicios de comunicación para la automatización de subestaciones~\cite{aftab2020}. La información de cada equipo se organiza en nodos lógicos con nombres normalizados, y la configuración de cada IED se describe en archivos de un lenguaje común (SCL), lo que permite que equipos de distintos fabricantes intercambien datos sin conversores de protocolo. La arquitectura se divide en tres niveles: proceso, donde están los transformadores de medida, las \textit{merging units} y los interruptores; bahía, donde están los IED de protección y control; y estación, donde están las interfaces de operación y las pasarelas hacia el centro de control~\cite{aftab2020}.

Sobre esta arquitectura circulan tres tipos de mensajes. Los \textit{Sampled Values} transportan muestras de corriente y tensión desde el nivel de proceso; los mensajes MMS se usan para supervisión y configuración entre bahía y estación sobre TCP/IP; y los mensajes GOOSE transportan, entre IED, los eventos que requieren respuesta rápida, como arranques de protección, órdenes de disparo y posiciones de interruptores~\cite{iec61850_8_1,aftab2020}. Los requisitos de desempeño de la norma asignan a los mensajes de disparo los tiempos de transferencia más exigentes, del orden de pocos milisegundos~\cite{iec61850_5}, y por eso GOOSE y \textit{Sampled Values} se encapsulan directamente en tramas Ethernet, sin capas de red ni de transporte.

\subsubsection{Mensajes GOOSE}

GOOSE sigue un modelo de publicador y suscriptor. Cada IED publica, en una dirección de multidifusión, el contenido de un conjunto de datos asociado a un bloque de control, identificado por el campo \textit{gocbRef}; los IED interesados se suscriben a esa dirección~\cite{iec61850_8_1}. Como no existe confirmación de recepción, la confiabilidad se logra por repetición: el mismo mensaje se retransmite de forma periódica mientras no haya cambios y, cuando cambia algún dato del conjunto, se emite de inmediato una ráfaga de retransmisiones con intervalos crecientes hasta volver al periodo de régimen~\cite{iec61850_8_1}.

Dos contadores del encabezado describen esa historia y son centrales en este trabajo:
\begin{itemize}
  \item \textit{stNum} (número de estado) aumenta cada vez que cambia el valor de algún dato del conjunto publicado.
  \item \textit{sqNum} (número de secuencia) aumenta con cada retransmisión sin cambio de estado y se reinicia cuando \textit{stNum} cambia.
\end{itemize}

En consecuencia, en operación normal \textit{stNum} permanece constante y \textit{sqNum} crece de manera regular~\cite{datasetgit}. Una actuación de protección se manifiesta como un incremento de \textit{stNum} acompañado del reinicio de \textit{sqNum}, mientras que un mensaje inyectado tiende a romper esa relación: aparecen saltos de \textit{stNum} sin reinicio de \textit{sqNum}, valores fuera de secuencia o paquetes adicionales. Por esta razón, Abu Nassar y Morsi~\cite{abunassar2024} y, siguiéndolos, Pacheco \textit{et al.}~\cite{pacheco} toman \textit{stNum}, \textit{sqNum} y las corrientes como las variables principales para identificar eventos.

\subsection{Ciberseguridad de los mensajes GOOSE}

\subsubsection{Vulnerabilidades y tipos de ataque}

El diseño de GOOSE privilegia la velocidad. El mensaje no identifica de forma verificable a su emisor y el suscriptor acepta, en esencia, cualquier trama con la dirección y el identificador correctos cuyos contadores sean coherentes con los que espera~\cite{youssef2016,reda2021}. Hoyos \textit{et al.}~\cite{hoyos2012} demostraron en laboratorio que un programa malicioso con acceso a la red de la subestación puede capturar, alterar y reinyectar mensajes GOOSE y alterar así el funcionamiento de la subestación. Trabajos posteriores mostraron que la inyección puede hacerse de forma sigilosa, imitando la evolución de los contadores~\cite{wright2018}, y verificaron, con análisis formal y con un banco de pruebas, que una subestación basada en GOOSE es vulnerable a intrusos con acceso a la red~\cite{reda2021}.

Los ataques considerados en este trabajo se agrupan en tres familias, según la clasificación del dataset utilizado~\cite{biswas2019,datasetgit}:
\begin{itemize}
  \item \textbf{Denegación de servicio (DoS).} El atacante inunda la red con tramas para congestionarla e impedir que los mensajes legítimos lleguen a tiempo.
  \item \textbf{Supresión de mensajes (MS).} El atacante inyecta una trama con \textit{stNum} o \textit{sqNum} alterados, de modo que el suscriptor descarte como obsoletos los mensajes legítimos posteriores.
  \item \textbf{Manipulación de datos (DM).} El atacante inyecta o repite tramas con contenido falso: mediciones de corriente, estado de un interruptor o un mensaje válido capturado anteriormente.
\end{itemize}

\subsubsection{Contramedidas y detección de intrusiones}

La norma IEC~62351-6 especifica mecanismos de seguridad para los mensajes de IEC~61850, entre ellos la autenticación de GOOSE~\cite{iec62351_6}. Su aplicación a GOOSE está condicionada por los requisitos de tiempo de estos mensajes, que dejan poco margen para operaciones criptográficas~\cite{hussain2020}. Por eso la detección de intrusiones se estudia como una defensa complementaria~\cite{quincozes2021}.

Los primeros sistemas de detección para subestaciones IEC~61850 se basaron en reglas~\cite{premaratne2010} y en especificaciones del comportamiento esperado de los mensajes. Hong \textit{et al.}~\cite{hong2014} integraron la detección en los equipos con la detección sobre los mensajes de multidifusión, GOOSE y \textit{Sampled Values}, y la extendieron a intrusiones simultáneas en varias subestaciones. A partir de allí, la literatura se desplazó hacia el aprendizaje automático. Ustun \textit{et al.} entrenaron clasificadores sobre mensajes GOOSE~\cite{ustun2021goose} y \textit{Sampled Values}~\cite{ustun2021sv} para separar eventos normales, incluidas fallas, de mensajes maliciosos; Malik \textit{et al.}~\cite{malik2022} usaron máquinas de vectores de soporte proximales; Elbez \textit{et al.} modelaron estadísticamente el tráfico GOOSE para detectar ataques de denegación de servicio~\cite{elbez2020} y estudiaron la detección temprana de ataques sobre este tráfico~\cite{elbez2024}; y Nhung-Nguyen \textit{et al.}~\cite{nhung2024} y Fernando \textit{et al.}~\cite{fernando2025} aplicaron, respectivamente, modelos de detección de anomalías y redes profundas, entre ellas LSTM, a la suplantación de GOOSE.

Dos resultados de esta literatura son especialmente pertinentes para este proyecto. El primero es que inspeccionar cada paquete de forma aislada no basta para detectar ataques que modifican levemente mensajes legítimos: Wang \textit{et al.}~\cite{wang2022} resumen el tráfico en ventanas deslizantes y lo clasifican con una LSTM bidireccional para detectar ataques originados en IED no confiables, considerando varios dispositivos. El segundo es que distinguir una falla de un ataque exige relacionar lo que ocurre en la red de comunicaciones con lo que ocurre en el sistema eléctrico: Semertzis \textit{et al.}~\cite{semertzis2024} proponen correlacionar eventos ciberfísicos de la subestación con un modelo que combina convolución sobre grafos y LSTM, y Abu Nassar y Morsi~\cite{abunassar2024} clasifican ataques y perturbaciones a partir de imágenes obtenidas con la transformada wavelet continua. La revisión de Quincozes \textit{et al.}~\cite{quincozes2021} señala, entre los retos abiertos del área, la necesidad de datasets actualizados, y un trabajo posterior del mismo grupo aborda la construcción de las variables de entrada de estos sistemas~\cite{quincozes2024}.

\subsection{Redes LSTM para clasificación de secuencias}

\subsubsection{Celda LSTM}

Las redes neuronales recurrentes procesan una secuencia elemento por elemento y mantienen un estado interno que resume lo observado. En su forma básica tienen dificultades para aprender dependencias de largo plazo, porque el gradiente que se propaga hacia atrás en el tiempo se atenúa o crece de forma exponencial. La red LSTM, propuesta por Hochreiter y Schmidhuber~\cite{hochreiter1997}, resuelve este problema con un estado de celda $\mathbf{c}_t$ que se actualiza de forma aditiva y con compuertas que regulan qué información entra, se conserva y sale. En la formulación habitual~\cite{greff2017}, para una entrada $\mathbf{x}_t$ y un estado oculto anterior $\mathbf{h}_{t-1}$:
\begin{align}
  \mathbf{f}_t &= \sigma\!\left(\mathbf{W}_f\mathbf{x}_t + \mathbf{U}_f\mathbf{h}_{t-1} + \mathbf{b}_f\right), \label{eq:lstm_f}\\
  \mathbf{i}_t &= \sigma\!\left(\mathbf{W}_i\mathbf{x}_t + \mathbf{U}_i\mathbf{h}_{t-1} + \mathbf{b}_i\right), \\
  \mathbf{o}_t &= \sigma\!\left(\mathbf{W}_o\mathbf{x}_t + \mathbf{U}_o\mathbf{h}_{t-1} + \mathbf{b}_o\right), \\
  \tilde{\mathbf{c}}_t &= \tanh\!\left(\mathbf{W}_c\mathbf{x}_t + \mathbf{U}_c\mathbf{h}_{t-1} + \mathbf{b}_c\right), \\
  \mathbf{c}_t &= \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{c}}_t, \\
  \mathbf{h}_t &= \mathbf{o}_t \odot \tanh\!\left(\mathbf{c}_t\right), \label{eq:lstm_h}
\end{align}
donde $\sigma$ es la función sigmoide, $\odot$ el producto elemento a elemento, y $\mathbf{f}_t$, $\mathbf{i}_t$ y $\mathbf{o}_t$ las compuertas de olvido, entrada y salida. Con $n$ unidades y una entrada de dimensión $F$, una capa LSTM tiene $4\,[\,n(F+n)+n\,]$ parámetros, por lo que el número de canales de entrada solo afecta el tamaño de la primera capa.

Para clasificar una secuencia, el último estado oculto se conecta a capas densas y a una salida \textit{softmax} con tantas neuronas como clases. Las redes recurrentes de este tipo son una de las familias habituales en clasificación de series de tiempo con aprendizaje profundo~\cite{ismailfawaz2019}, y su ventaja en este problema es que aprenden directamente de las variables extraídas de los paquetes, sin transformadas previas~\cite{pacheco}. El entrenamiento se hace con el optimizador Adam~\cite{kingma2015} y con \textit{dropout} como regularización~\cite{srivastava2014}.

\subsubsection{Series multivariadas y fusión de fuentes}

Cuando la información proviene de varias fuentes, existen dos estrategias básicas para combinarla~\cite{baltrusaitis2019}. En la fusión temprana, las variables de todas las fuentes se concatenan en un solo vector de entrada por instante y un único modelo aprende sobre el conjunto. En la fusión tardía, cada fuente se procesa con su propio modelo y se combinan las decisiones. La fusión temprana permite que el modelo aprenda relaciones entre fuentes en un mismo instante, pero exige que estén alineadas en el tiempo. En este trabajo cada IED es una fuente, y la rejilla temporal común descrita en la Sección~\ref{sec:rejilla} es el mecanismo de alineación que hace posible la fusión temprana.

\subsection{Evaluación de clasificadores}

\subsubsection{Métricas}

Sea $TP_c$, $FP_c$ y $FN_c$ el número de verdaderos positivos, falsos positivos y falsos negativos de la clase $c$. La exhaustividad (\textit{recall}), la precisión y la medida F1 de la clase son~\cite{sokolova2009}:
\begin{equation}
  R_c = \frac{TP_c}{TP_c + FN_c}, \qquad
  P_c = \frac{TP_c}{TP_c + FP_c}, \qquad
  F1_c = \frac{2\,P_c\,R_c}{P_c + R_c},
  \label{eq:metricas}
\end{equation}
y el macro-F1 es su promedio sobre las $C$ clases, $\text{macro-F1} = \frac{1}{C}\sum_{c} F1_c$. A diferencia de la exactitud, el macro-F1 da el mismo peso a todas las clases, lo cual es necesario cuando la clase de interés es minoritaria~\cite{sokolova2009}: en un problema donde la mayoría de las muestras son normales, un clasificador que nunca detecta ataques puede tener una exactitud alta.

\subsubsection{Partición de los datos, fuga de información y atajos}\label{sec:fuga}

La estimación del desempeño solo es válida si los datos de prueba son independientes de los de entrenamiento. Cuando las muestras tienen estructura de grupo, como varias trazas tomadas del mismo escenario, una partición aleatoria reparte muestras casi idénticas a ambos lados y sobreestima el desempeño. La práctica recomendada es la validación cruzada por bloques, que deja grupos completos fuera del entrenamiento~\cite{roberts2017}. El caso general se conoce como fuga de información: el modelo dispone, durante el entrenamiento, de información sobre la respuesta que no tendría en uso real~\cite{kaufman2012}.

Un problema relacionado es el aprendizaje por atajos: una red profunda puede alcanzar buen desempeño apoyándose en regularidades accidentales del conjunto de datos, como la posición de una muestra dentro de la captura, en lugar de en la característica que se quiere detectar~\cite{geirhos2020}. Estos atajos no se transfieren a datos nuevos y solo se revelan con pruebas diseñadas para ello. Por último, el resultado de entrenar una red depende de la inicialización aleatoria y del orden de los datos, de manera que una comparación entre métodos debe repetirse con varias semillas y reportar su variabilidad~\cite{bouthillier2021}.

\subsection{Trabajo de referencia}

\subsubsection{Dataset de Biswas \textit{et al.}}\label{sec:dataset}

El dataset~\cite{biswas2019,datasetgit} contiene trazas de comunicación GOOSE generadas a partir del modelo de una subestación de distribución de 66/11~kV con 4 barras y 18 IED (Fig.~\ref{fig:unifilar}): IED de línea (prefijo L), de transformador (T), de acople de barras (B) y de deslastre por baja frecuencia (UFIED). Cada escenario es una captura de red de 10 minutos. Cada IED publica una vez por segundo tres bloques de control, STATUS, ALARM y MEASUREMENT, de modo que una traza tiene alrededor de 1800 paquetes por IED~\cite{pacheco}.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.85\textwidth]{figuras/unifilar_subestacion}
  \caption{Diagrama unifilar de la subestación del dataset. Tomado de~\cite{datasetgit}}
  \label{fig:unifilar}
\end{figure}

El dataset reúne 14 escenarios en tres clases (Tabla~\ref{tab:escenarios}). Los ataques se generaron tomando como base la captura normal sin carga variable e insertando o modificando tramas~\cite{datasetgit}; esta decisión de diseño tiene consecuencias que se analizan en la Sección~\ref{sec:falsas}.

\begin{table}[H]
  \centering
  \caption{Escenarios del dataset. Instantes e IED según la documentación de~\cite{datasetgit}}
  \label{tab:escenarios}
  \footnotesize
  \begin{tabularx}{\textwidth}{@{}llX@{}}
    \toprule
    Clase & Escenario & Descripción \\
    \midrule
    Normal & Sin carga variable & Operación estable; \textit{stNum} constante y \textit{sqNum} creciente \\
           & Con carga variable & Operación estable con variación de la carga \\
    \midrule
    Perturbación & Protección de barra & Falla en la barra 1 de 66~kV; LIED10 dispara CB-10 y luego CB-11, CB-12 y CB-13 \\
                 & Falla de interruptor & Falla en el alimentador de LIED11; CB-11 no abre y se disparan CB-10, CB-12 y CB-13 \\
                 & Baja frecuencia & UFIED ordena el deslastre escalonado de los alimentadores de 11~kV según su prioridad \\
    \midrule
    Ataque & DoS/AS1 & LIED10 y LIED12 inyectan 5000 tramas cada uno (12,5--22,1~s y 54,7--68,3~s) \\
           & MS/AS1 & LIED10 y LIED12 inyectan una trama con \textit{stNum} alterado y \textit{sqNum} distinto de cero (13,9~s y 18,9~s) \\
           & MS/AS2 & LIED10 y LIED12 repiten una trama con \textit{stNum} alterado, \textit{sqNum}~=~0 y marca de tiempo antigua (10,4~s y 15,5~s) \\
           & MS/AS3 & Igual que MS/AS2, con marca de tiempo válida (10,4~s y 15,5~s) \\
           & MS/AS4 & LIED10 inyecta una trama con \textit{sqNum}~=~9999 (12,7~s) \\
           & DM/AS1 & LIED10 inyecta tres tramas con corrientes falsas (11,9~s, 22,5~s y 33,1~s) \\
           & DM/AS2 & LIED11 inyecta una trama que cambia el estado del interruptor (12,3~s) \\
           & DM/AS3 & LIED11 repite tramas con interruptor abierto (53,8~s y 54,8~s) y LIED22 repite corrientes de falla (155,8--159,9~s) \\
           & Compuesto & LIED11 inyecta \textit{stNum} alto (11,3~s) y luego modifica el estado de CB-11 (16,3~s) \\
    \bottomrule
  \end{tabularx}
\end{table}

\subsubsection{Clasificador GOOSE de Pacheco \textit{et al.}}\label{sec:pacheco}

El primer clasificador de~\cite{pacheco} recibe, para una traza, la secuencia de valores de corriente, \textit{stNum} y \textit{sqNum} de sus paquetes y la asigna a una de tres clases. Sus características principales son:
\begin{itemize}
  \item \textbf{Selección de datos.} Se usan todos los casos del dataset excepto DoS y el ataque compuesto. Para las clases Normal y Perturbación se toman las trazas de LIED10, LIED22, LIED12 y LIED21; para la clase Ataque, las de LIED10 y LIED12 (Tabla~II de~\cite{pacheco}). El conjunto resultante tiene 29 muestras.
  \item \textbf{Modelo.} Dos capas LSTM de 64 y 32 unidades, una capa densa de 32 neuronas y una salida \textit{softmax} de 3 neuronas, con \textit{dropout} intermedio (Tabla~\ref{tab:modelo}). Se entrena con Adam, entropía cruzada categórica, 20 épocas, lotes de 32 y balanceo de clases.
  \item \textbf{Intervalo de adquisición.} La exactitud se evalúa en función del número de paquetes analizados; con los primeros 700 se alcanza 100\,\%. Al desplazar el inicio de la ventana de 700 paquetes, la exactitud varía entre 83\,\% y 100\,\%.
  \item \textbf{Evaluación.} Partición aleatoria de 80\,\% para entrenamiento y 20\,\% para validación, es decir, 23 y 6 muestras.
\end{itemize}

El artículo advierte que 6 muestras de validación limitan la generalización estadística del resultado y que harían falta conjuntos de prueba mayores~\cite{pacheco}. Estos puntos, junto con la exclusión de dos tipos de ataque y el uso de 4 de los 18 IED, definen el espacio de mejora que aborda este proyecto.


% =====================================================================
%  4. METODOLOGÍA
% =====================================================================
\newpage
\section{METODOLOGÍA}

\subsection{Visión general}

El trabajo se desarrolló en cuatro etapas encadenadas. Cada una produce un insumo de la siguiente:
\begin{enumerate}[label=\arabic*.]
  \item \textbf{Extracción.} Decodificación de las 14 capturas de red y generación de una traza por cada par (escenario, IED), con las variables de~\cite{pacheco}.
  \item \textbf{Línea base.} Réplica del clasificador de~\cite{pacheco} con su selección de datos, su arquitectura y su protocolo de evaluación.
  \item \textbf{Mapa de evidencia.} Comparación de cada traza con la operación normal del mismo IED para establecer, sin entrenar ningún modelo, qué IED registran cada evento y en qué instantes.
  \item \textbf{Modelo extendido.} Construcción de una representación común para los 18 IED, entrenamiento con la misma arquitectura de la línea base y comparación de ambos enfoques con un protocolo que separa escenarios completos.
\end{enumerate}

La Tabla~\ref{tab:comparacion_enfoques} resume las diferencias entre la línea base y el modelo extendido, que se detallan en las subsecciones siguientes.

\begin{table}[H]
  \centering
  \caption{Diferencias entre el clasificador de referencia y el modelo extendido}
  \label{tab:comparacion_enfoques}
  \footnotesize
  \begin{tabularx}{\textwidth}{@{}p{3.1cm}XX@{}}
    \toprule
    Aspecto & Línea base~\cite{pacheco} & Modelo extendido (este trabajo) \\
    \midrule
    IED utilizados & 4 (LIED10, LIED12, LIED21 y LIED22); para Ataque, solo LIED10 y LIED12 & Los 18 IED de la subestación \\
    Escenarios & 12 (excluye DoS y ataque compuesto) & Los 14 del dataset \\
    Muestra & La traza de un IED en un escenario & Una ventana de tiempo de la subestación completa \\
    Eje de la secuencia & Índice de paquete: 700 paquetes, cerca de 233~s a 3 paquetes por segundo & Rejilla uniforme de 1~s: ventanas de 60~s con paso de 30~s \\
    Variables por paso & $I_{L1}$, $I_{L2}$, $I_{L3}$, \textit{stNum} y \textit{sqNum} (5) & Las mismas más la tasa de paquetes, por cada IED: $18\times 6 = 108$ canales \\
    Etiqueta & La clase del escenario & La clase del escenario solo si la ventana contiene evidencia del evento; en otro caso, Normal \\
    Número de muestras & 29 & 277 ventanas (205 Normal, 57 Perturbación y 15 Ataque) \\
    Evaluación & Partición aleatoria 80/20 (23 y 6 muestras), una ejecución & Validación cruzada dejando un escenario fuera (14 pliegues), 5 semillas \\
    Balanceo de clases & Sí, método no especificado & Pesos de clase calculados con el entrenamiento \\
    Métrica principal & Exactitud & Macro-F1, \textit{recall} por clase, eventos detectados y falsas alarmas \\
    Arquitectura & Tabla~\ref{tab:modelo} & La misma; solo cambia la dimensión de entrada \\
    \bottomrule
  \end{tabularx}
\end{table}

\subsection{Extracción de variables GOOSE}

Se desarrolló un decodificador de GOOSE en Python, apoyado en Scapy~\cite{scapy} para la lectura de las capturas, que no modifica el dataset fuente. Para cada paquete se registran el instante de captura, el IED emisor, el bloque de control (\textit{gocbRef}), \textit{stNum}, \textit{sqNum} y, en los paquetes de medición, las corrientes de fase $I_{L1}$, $I_{L2}$ e $I_{L3}$. El resultado son 252 trazas: 14 escenarios por 18 IED. Cada traza tiene 1800 paquetes, 600 por bloque de control, o entre 1801 y 1805 en las trazas de ataque con tramas inyectadas. En el escenario DoS, las trazas de LIED10 y LIED12 contienen además las tramas de la inundación, 5000 en cada una según la documentación del dataset~\cite{datasetgit}.

El artículo de referencia no describe cómo se combinan los tres bloques de control en una sola secuencia, de modo que se tomaron las siguientes decisiones, que se aplican por igual a la línea base y al modelo extendido:
\begin{itemize}
  \item Los paquetes STATUS y ALARM, que no contienen mediciones, reciben de forma causal la última corriente disponible. Los paquetes anteriores a la primera medición usan esa primera medición, para no introducir ceros artificiales.
  \item \textit{stNum} y \textit{sqNum} corresponden siempre al paquete actual, y su continuidad se verifica por bloque de control, sin mezclar bloques.
  \item Cada ejecución registra un resumen criptográfico del código, de los datos y de la configuración, de modo que ningún resultado se reutiliza con una configuración distinta de la que lo produjo.
\end{itemize}

Antes de entrenar se auditó el contenido de las trazas de ataque comparándolas, paquete a paquete, con la captura normal sin carga variable, que es la base a partir de la cual se generaron~\cite{datasetgit}. La auditoría es la que permite reconstruir el conjunto de muestras de la línea base (Sección~\ref{sec:metodo_base}) y es el antecedente directo del mapa de evidencia.

\subsection{Línea base: réplica del clasificador de referencia}\label{sec:metodo_base}

Se implementó la arquitectura de la Tabla~III de~\cite{pacheco}, reproducida en la Tabla~\ref{tab:modelo}, con el optimizador Adam~\cite{kingma2015}, entropía cruzada categórica, 20 épocas y lotes de 32. La implementación usa TensorFlow~\cite{abadi2016}. Con las 5 variables de entrada de la línea base, el modelo tiene 31\,491 parámetros entrenables.

\begin{table}[H]
  \centering
  \caption{Arquitectura LSTM utilizada en todos los experimentos, tomada de la Tabla~III de~\cite{pacheco}}
  \label{tab:modelo}
  \begin{tabular}{lccl}
    \toprule
    Capa & Unidades & Activación & Parámetros adicionales \\
    \midrule
    LSTM    & 64 & --      & Devuelve la secuencia completa \\
    Dropout & -- & --      & 30\,\% \\
    LSTM    & 32 & --      & Devuelve el último estado \\
    Dropout & -- & --      & 30\,\% \\
    Densa   & 32 & ReLU    & -- \\
    Dropout & -- & --      & 20\,\% \\
    Densa   & 3  & softmax & -- \\
    \bottomrule
  \end{tabular}
\end{table}

El artículo no publica la lista de sus 29 muestras ni la semilla aleatoria, y la aplicación literal de su Tabla~II produce 34 trazas, no 29. El conjunto se reconstruyó así: las 8 trazas normales y las 12 de perturbación de los cuatro IED de la Tabla~II, más las 9 trazas de ataque de esos mismos IED que la auditoría encontró distintas de la captura normal. Estas 9 trazas son DM/AS1 en LIED10, DM/AS3 en LIED22, MS/AS1, MS/AS2 y MS/AS3 en LIED10 y LIED12, y MS/AS4 en LIED10. La reconstrucción reproduce el total de 29 y el reparto de 23 y 6, pero incluye una traza de LIED22 en la clase Ataque, que la Tabla~II no contempla; es una hipótesis sobre el conjunto original y no una certeza.

El balanceo de clases, cuyo método el artículo no especifica, se hizo por sobremuestreo del conjunto de entrenamiento. La partición 80/20 se generó con distintas semillas hasta encontrar una que reprodujera el resultado publicado. Con esa configuración se repitieron los dos barridos del artículo: el intervalo de adquisición, de 100 a 1800 paquetes, y el índice inicial de una ventana de 700 paquetes, de 0 a 1100 en pasos de 10. A diferencia del artículo, ambos barridos se repitieron con 7 u 8 semillas para medir la dispersión.

\subsection{Mapa de evidencia}\label{sec:metodo_mapa}

En el dataset todas las trazas de un escenario llevan la etiqueta del escenario, aunque el evento solo haya alterado las señales de algunos IED~\cite{pacheco}. Para saber cuáles, cada traza se comparó con la traza del mismo IED en la captura normal sin carga variable, buscando dos tipos de evidencia:
\begin{itemize}
  \item \textbf{Cambio en mensajes.} Paquetes de más o de menos, cambios de \textit{stNum}, cambios de \textit{stNum} sin reinicio de \textit{sqNum} y paquetes cuyo contenido no aparece en la referencia, siempre que el cambio esté localizado en el tiempo.
  \item \textbf{Cambio en corrientes.} Fracción de paquetes cuya corriente se aparta más de 6 desviaciones estándar de la referencia, con un mínimo del 1\,\% de la traza.
\end{itemize}

Para cada par (escenario, IED) se guardan además los intervalos de tiempo en que aparece la evidencia. El procedimiento depende de dos umbrales y de la captura de referencia; para comprobar que el resultado no es consecuencia de esas elecciones, el mapa se recalculó con 5 valores del umbral de desviación (3, 4, 6, 8 y 10 desviaciones estándar), 4 fracciones mínimas (0,5, 1, 2 y 5\,\%) y las dos capturas normales como referencia, para un total de 40 variantes.

\subsection{Modelo extendido: rejilla temporal y fusión de IED}

\subsubsection{Rejilla temporal de 1~s}\label{sec:rejilla}

La línea base indexa la secuencia por número de paquete. Esa representación tiene dos inconvenientes cuando se quieren combinar varios IED. El primero es que el paquete $k$ de un IED no corresponde al mismo instante que el paquete $k$ de otro si alguno recibió tramas adicionales. El segundo es que un ataque de inundación agrega miles de paquetes en pocos segundos, de modo que una ventana definida por número de paquetes quedaría ocupada casi por completo por el ataque y representaría una fracción mínima de la captura.

Por eso cada traza se convierte a una rejilla uniforme de 1~s, que coincide con el periodo de publicación del dataset. Para cada IED y cada segundo $t$ se construye un vector de 6 canales:
\begin{equation}
  \mathbf{g}^{(i)}_t = \left[\, I_{L1},\; I_{L2},\; I_{L3},\; \textit{stNum},\; \textit{sqNum},\; r \,\right]^{(i)}_t ,
  \label{eq:rejilla}
\end{equation}
donde las corrientes son el último valor recibido en ese segundo, \textit{stNum} y \textit{sqNum} son el máximo entre los paquetes del segundo y $r$ es la tasa, es decir, el número de paquetes recibidos en ese segundo. Los segundos sin paquetes conservan el último valor conocido y tasa cero. La tasa de paquetes no hace parte de las variables de~\cite{pacheco}; se añadió para que la inundación y los paquetes inyectados sigan siendo visibles después de resumir cada segundo en un solo vector.

\subsubsection{Fusión de IED}

Con todos los IED en la misma rejilla, sus vectores se concatenan para formar la entrada de la red. Para un conjunto de IED $S$ y una ventana de $W$ segundos que empieza en $s$, la muestra es la matriz
\begin{equation}
  \mathbf{X}_s = \begin{bmatrix}
    \mathbf{g}^{(1)}_{s} & \mathbf{g}^{(2)}_{s} & \cdots & \mathbf{g}^{(|S|)}_{s} \\
    \vdots & \vdots & & \vdots \\
    \mathbf{g}^{(1)}_{s+W-1} & \mathbf{g}^{(2)}_{s+W-1} & \cdots & \mathbf{g}^{(|S|)}_{s+W-1}
  \end{bmatrix} \in \mathbb{R}^{\,W \times 6|S|},
  \label{eq:fusion}
\end{equation}
en la que cada fila es un instante y cada bloque de 6 columnas es un IED, como muestra la Fig.~\ref{fig:esquema}. Con $W=60$ y los 18 IED, cada muestra tiene dimensión $60\times 108$. Esta es una fusión temprana~\cite{baltrusaitis2019}: en cada paso de tiempo la LSTM recibe el estado de toda la subestación y puede relacionar, por ejemplo, el arranque de una protección en un IED con el cambio de corriente en los vecinos. Las ventanas se toman con paso de 30~s; también se evaluaron ventanas de 30~s con paso de 15~s y de 120~s con paso de 60~s.

La arquitectura no cambia. Solo aumenta la dimensión de entrada de la primera capa LSTM, con lo que el modelo pasa de 31\,491 a 57\,859 parámetros.

Para separar el efecto de usar más IED del efecto de la forma de combinarlos, se definieron dos modos:
\begin{itemize}
  \item \textbf{Modo traza.} Cada par (escenario, IED) aporta sus propias ventanas, de dimensión $W\times 6$, como muestras independientes. Es la extensión directa de la línea base: más IED significa más muestras.
  \item \textbf{Modo fusión.} Una muestra es una ventana del escenario con los canales de todos los IED del conjunto, según la ecuación~\eqref{eq:fusion}. Más IED significa más canales por muestra.
\end{itemize}

Y los siguientes conjuntos de IED:
\begin{itemize}
  \item \textbf{Tabla~II por clase.} La selección literal de~\cite{pacheco}: cuatro IED para Normal y Perturbación y dos para Ataque.
  \item \textbf{Tabla~II.} LIED10, LIED12, LIED21 y LIED22 en todas las clases.
  \item \textbf{Tabla~II más LIED11.} Los cuatro anteriores y LIED11.
  \item \textbf{Todos.} Los 18 IED.
  \item \textbf{IED con evidencia.} Los IED que el mapa de evidencia marca en los escenarios de entrenamiento de cada pliegue. Se calcula sin usar el escenario de prueba.
  \item \textbf{Un solo IED.} Un clasificador por cada uno de los 18 IED, para medir el aporte individual.
\end{itemize}

\subsubsection{Etiquetado por evento}

Etiquetar todas las ventanas de un escenario con la clase del escenario, como hace la línea base con sus trazas, introduce etiquetas incorrectas cuando la unidad de análisis es una ventana. En MS/AS1, por ejemplo, el ataque es una trama inyectada cerca del segundo 14; las ventanas posteriores al segundo 60 tienen exactamente el mismo contenido que la captura normal, y etiquetarlas como ataque le enseña a la red una asociación falsa. Se definió entonces el etiquetado por evento: una ventana $[s,\, s+W)$ de un escenario de clase $c$ recibe la etiqueta
\begin{equation}
  y_s = \begin{cases}
    c, & \text{si } [s,\, s+W) \text{ se cruza con algún intervalo de evidencia de los IED observados,}\\
    \text{Normal}, & \text{en otro caso,}
  \end{cases}
  \label{eq:etiqueta}
\end{equation}
donde los intervalos de evidencia son los obtenidos en la Sección~\ref{sec:metodo_mapa}. Con los 18 IED en modo fusión, el etiquetado produce 277 ventanas: 205 normales (40 de las dos capturas normales y 165 de tramos sin evidencia en capturas con evento), 57 de perturbación y 15 de ataque. El etiquetado por escenario se conserva únicamente para reproducir el protocolo de~\cite{pacheco} sobre ventanas.

\subsubsection{Representaciones alternativas}

Además de la representación absoluta de la ecuación~\eqref{eq:rejilla}, se evaluaron dos variantes diseñadas para probar una hipótesis sobre el origen de las falsas alarmas (Sección~\ref{sec:falsas}):
\begin{itemize}
  \item \textbf{Diferencial.} \textit{stNum} y \textit{sqNum} se reemplazan por su cambio respecto al segundo anterior, comprimido con la función $\operatorname{sgn}(x)\ln(1+|x|)$. Se elimina así el valor absoluto de \textit{sqNum}, que crece durante toda la captura.
  \item \textbf{Invariante.} Igual que la diferencial y, además, las corrientes se suavizan con un promedio móvil causal de 10~s.
\end{itemize}

\subsection{Entrenamiento y evaluación}\label{sec:metodo_eval}

Todos los experimentos del modelo extendido usan la arquitectura de la Tabla~\ref{tab:modelo}, Adam con tasa de aprendizaje de $10^{-3}$, entropía cruzada categórica, 20 épocas y lotes de 32, igual que la línea base. Cada canal se normaliza restando la media y dividiendo por la desviación estándar del conjunto de entrenamiento. El desbalance se trata con pesos de clase inversamente proporcionales a la frecuencia, $w_c = N / (C\, n_c)$, donde $N$ es el número de ventanas de entrenamiento, $C$ el número de clases y $n_c$ el número de ventanas de la clase $c$. La normalización y los pesos se calculan solo con los datos de entrenamiento de cada pliegue.

La evaluación es una validación cruzada que deja un escenario fuera: en cada uno de los 14 pliegues, las ventanas de un escenario completo forman el conjunto de prueba y la red se entrena con los otros 13. Ningún escenario aporta datos a ambos lados, que es la condición para que la estimación refleje generalización~\cite{roberts2017}. Como el dataset tiene un solo escenario de cada tipo de evento, esta prueba es exigente: en cada pliegue la red debe reconocer un ataque o una perturbación que no vio durante el entrenamiento, a partir de lo que aprendió de los demás. Cada configuración se repite con 5 semillas (0 a 4) y se reportan la media y la desviación estándar entre semillas~\cite{bouthillier2021}.

Se usan cuatro medidas, calculadas sobre las predicciones de los 14 pliegues:
\begin{itemize}
  \item \textbf{Macro-F1 y \textit{recall} por clase}, según la ecuación~\eqref{eq:metricas}. La exactitud se reporta como dato secundario, porque la mayoría de las ventanas son normales.
  \item \textbf{Eventos detectados.} Un evento se considera detectado si al menos una de las ventanas que lo contienen se clasifica en su clase. Hay 12 eventos: 3 perturbaciones y 9 ataques.
  \item \textbf{Falsas alarmas en operación normal.} Fracción de las ventanas de las dos capturas normales clasificadas como perturbación o ataque.
  \item \textbf{Falsas alarmas según la posición.} La medida anterior, separando las ventanas que tocan los primeros 70~s de la captura de las demás.
\end{itemize}

La batería completa comprende 33 configuraciones (15 combinaciones de modo, conjunto, etiquetado, representación y ventana, y 18 clasificadores de un solo IED) por 5 semillas, es decir, 165 validaciones cruzadas de 14 pliegues. Se ejecutó en CPU, en Linux con TensorFlow~2.21, y tomó cerca de 7,5 horas en un equipo de 2 núcleos.


% =====================================================================
%  5. RESULTADOS Y ANÁLISIS
% =====================================================================
\newpage
\section{RESULTADOS Y ANÁLISIS}

\subsection{Réplica de la línea base}

\subsubsection{Resultado publicado}

Con las 29 muestras reconstruidas, una ventana de 700 paquetes desde el índice 0 y la semilla 3, el modelo alcanza una exactitud de validación de 100\,\%: 6 de 6 muestras, con dos de cada clase (Fig.~\ref{fig:replica}). El resultado coincide con las Figuras~4 y~5 de~\cite{pacheco} y se verificó volviendo a ejecutar la misma configuración con la versión final del código.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.40\textwidth]{figuras/fig5_matriz_confusion}\hfill
  \includegraphics[width=0.57\textwidth]{figuras/fig4_curvas_loss_accuracy}
  \caption{Réplica de la línea base. Izquierda: matriz de confusión de validación (6 muestras), equivalente a la Fig.~5 de~\cite{pacheco}. Derecha: pérdida y exactitud durante el entrenamiento, equivalente a la Fig.~4 de~\cite{pacheco}}
  \label{fig:replica}
\end{figure}

Tres observaciones acompañan ese resultado:
\begin{itemize}
  \item \textbf{Depende de la partición.} Con la misma configuración, las semillas 0 a 7 dan exactitudes entre 50\,\% y 83\,\%; solo la semilla 3 llega a 100\,\%. El valor publicado corresponde a una partición favorable, no a una propiedad estable del método.
  \item \textbf{La resolución es baja.} Con 6 muestras de validación, cada acierto vale 16,7 puntos porcentuales, limitación que el propio artículo reconoce.
  \item \textbf{El margen es estrecho.} Las dos muestras de ataque de validación se clasifican con una probabilidad de ataque cercana a 0,50 frente a 0,35 para operación normal, y las normales con 0,40 frente a 0,37. La separación entre ambas clases es débil.
\end{itemize}

La causa de ese margen estrecho la explica la auditoría de las trazas. De las 28 trazas de ataque que resultan de tomar los cuatro IED de la Tabla~II en los 7 escenarios de ataque considerados, solo 9 difieren de la captura normal; las otras 19 tienen exactamente el mismo contenido GOOSE y llevan, sin embargo, la etiqueta de ataque. Y las 9 que difieren lo hacen en muy pocos paquetes: son copias de la captura normal con entre 1 y 5 tramas insertadas en una secuencia de 1800.

Hay un segundo factor. La partición aleatoria reparte trazas del mismo escenario, tomadas de IED distintos, entre entrenamiento y validación. La validación mide entonces qué tan bien reconoce la red un escenario que ya vio desde otro IED, y no cómo responde ante un evento nuevo. Este es el caso de dependencia por grupos descrito en la Sección~\ref{sec:fuga}, y es la razón por la que la comparación de la Sección~\ref{sec:res_comparacion} usa otro protocolo.

\subsubsection{Intervalo de adquisición e índice inicial}

La Fig.~\ref{fig:fig2} muestra la exactitud en función del número de paquetes analizados. Con la semilla 3, la exactitud es de 67\,\% hasta 500 paquetes y de 100\,\% entre 600 y 1000 y entre 1200 y 1400, lo que es consistente con el artículo, donde 700 paquetes bastan.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.78\textwidth]{figuras/fig2_intervalo_adquisicion}
  \caption{Exactitud de validación en función del intervalo de adquisición, equivalente a la Fig.~2 de~\cite{pacheco}. La curva corresponde a la semilla 3 y la banda a la media más y menos una desviación estándar entre 8 semillas}
  \label{fig:fig2}
\end{figure}

El barrido del índice inicial (Fig.~\ref{fig:fig3}) no reproduce la forma de la curva publicada. Aquí la exactitud es de 100\,\% de manera continua entre los índices 0 y 740 y cae a valores entre 50\,\% y 83\,\% a partir de 750; en~\cite{pacheco} la base es 83\,\% con máximos aislados cerca de 300, 470 y 600. La diferencia es esperable si las 29 muestras o la semilla no son las mismas, y no puede resolverse sin esos datos. En los dos barridos, la media entre semillas se mantiene entre 0,60 y 0,75, lo que confirma que los máximos de 100\,\% corresponden a particiones específicas.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.9\textwidth]{figuras/fig3_indice_inicial}
  \caption{Exactitud de validación en función del índice inicial, con ventana de 700 paquetes, equivalente a la Fig.~3 de~\cite{pacheco}. Las líneas verticales marcan los índices 300, 470 y 600 citados en~\cite{pacheco}}
  \label{fig:fig3}
\end{figure}

Un aspecto de este barrido merece atención. Los ataques ocurren entre los segundos 10 y 66 de la captura, es decir, dentro de los primeros 200 paquetes, con la única excepción de la segunda parte de DM/AS3. Una ventana que empieza en el índice 300 ya no contiene la trama inyectada y, sin embargo, la exactitud se mantiene en 100\,\% hasta el índice 740. En ese rango la red no puede estar reconociendo la trama del ataque, sino alguna característica indirecta de las trazas. Identificarla queda fuera del alcance de la réplica, pero el hecho refuerza la necesidad de un protocolo de evaluación distinto.
% NOTA PARA REVISAR: una hipótesis que vale la pena comprobar es el desfase de un paquete que la trama
% insertada introduce en el resto de la secuencia (la traza de ataque tiene 1801 paquetes), que cambia la
% fase del ciclo STATUS/ALARM/MEASUREMENT respecto a la captura normal. No está verificada.

\subsection{IED que registran cada evento}\label{sec:res_mapa}

La Fig.~\ref{fig:mapa} presenta el mapa de evidencia de los 14 escenarios en los 18 IED y la Tabla~\ref{tab:mapa} lo resume.

\begin{figure}[H]
  \centering
  \includegraphics[width=\textwidth]{figuras/mapa_evidencia}
  \caption{Evidencia de cada evento en cada IED frente a la operación normal del mismo IED. En negrita, los IED de la Tabla~II de~\cite{pacheco}}
  \label{fig:mapa}
\end{figure}

\begin{table}[H]
  \centering
  \caption{IED con evidencia de cada evento}
  \label{tab:mapa}
  \footnotesize
  \begin{tabularx}{\textwidth}{@{}p{4.6cm}X@{}}
    \toprule
    Evento & IED con evidencia \\
    \midrule
    MS/AS1, MS/AS2, MS/AS3 y DoS/AS1 & LIED10 y LIED12 \\
    MS/AS4 y DM/AS1 & LIED10 \\
    DM/AS2 y ataque compuesto & LIED11 \\
    DM/AS3 & LIED11 y LIED22 \\
    Falla de interruptor y protección de barra & 13 IED: BIED100, LIED10, LIED11, LIED12, LIED20, LIED21, LIED22, LIED30, LIED32, LIED40, LIED41, TIED13 y TIED23 \\
    Baja frecuencia & 17 IED: todos excepto BIED100. Con cambio en mensajes: LIED31, LIED32, LIED33, LIED42, LIED43 y UFIED \\
    \bottomrule
  \end{tabularx}
\end{table}

De este mapa se desprenden cuatro hechos:
\begin{itemize}
  \item \textbf{Los ataques dejan rastro en muy pocos IED.} Solo LIED10, LIED11, LIED12 y LIED22 registran algún ataque, y lo hacen únicamente como cambio en mensajes. Las perturbaciones, en cambio, se observan en la mayor parte de la subestación, porque una falla altera las corrientes de muchos alimentadores.
  \item \textbf{La línea base no puede observar tres ataques.} Con los dos IED que~\cite{pacheco} usa para la clase Ataque, LIED10 y LIED12, no queda registro de DM/AS2, DM/AS3 ni del ataque compuesto. Con sus cuatro IED siguen sin registrarse DM/AS2 y el compuesto, que solo aparecen en LIED11.
  \item \textbf{La mayor parte de la evidencia está fuera de la Tabla~II.} De los 57 pares (escenario, IED) con evidencia de un evento, 35 corresponden a IED que la línea base no usa.
  \item \textbf{La baja frecuencia se manifiesta en la red de 11~kV.} Los cambios en mensajes de este evento aparecen en los IED de los alimentadores que se deslastran y en UFIED, ninguno de los cuales pertenece a la Tabla~II.
\end{itemize}

El análisis de sensibilidad confirma que el mapa no depende de los umbrales. Con la captura sin carga variable como referencia, las 20 combinaciones de umbral de desviación y fracción mínima producen exactamente el mismo mapa: los mismos 57 pares en los 12 escenarios con evento. Al usar como referencia la captura con carga variable cambian, como es de esperar, los IED con evidencia de corriente en las perturbaciones, pero no los IED que registran ataques. En las 40 variantes LIED11 es el único IED que registra DM/AS2 y el ataque compuesto.

\subsection{Comparación entre la línea base y el modelo extendido}\label{sec:res_comparacion}

\subsubsection{Resultados globales}

La Tabla~\ref{tab:resultados} y la Fig.~\ref{fig:comparacion} comparan las configuraciones principales con el mismo protocolo: validación dejando un escenario fuera, 5 semillas, ventanas de 60~s con paso de 30~s y la arquitectura de la Tabla~\ref{tab:modelo}.

\begin{table}[H]
  \centering
  \caption{Desempeño por configuración (media $\pm$ desviación estándar entre 5 semillas)}
  \label{tab:resultados}
  \footnotesize
  \begin{tabularx}{\textwidth}{@{}llXccc@{}}
    \toprule
    Modo & Conjunto de IED & Etiquetado & Macro-F1 & Eventos detectados (de 12) & Falsas alarmas en Normal \\
    \midrule
    Fusión & \textbf{Los 18 IED} & Evento & \textbf{0,756 $\pm$ 0,045} & \textbf{11,6 $\pm$ 0,5} & \textbf{0,265 $\pm$ 0,068} \\
    Fusión & IED con evidencia & Evento & 0,734 $\pm$ 0,072 & 11,4 $\pm$ 0,5 & 0,265 $\pm$ 0,068 \\
    Fusión & LIED10, 11, 12 y 32 & Evento & 0,690 $\pm$ 0,060 & 11,2 $\pm$ 0,4 & 0,445 $\pm$ 0,065 \\
    Fusión & Tabla~II más LIED11 & Evento & 0,670 $\pm$ 0,031 & 11,0 $\pm$ 0,0 & 0,513 $\pm$ 0,055 \\
    Fusión & Tabla~II (4 IED) & Evento & 0,628 $\pm$ 0,016 & 8,0 $\pm$ 0,7 & 0,483 $\pm$ 0,090 \\
    \midrule
    Traza & Tabla~II por clase & Escenario & 0,575 $\pm$ 0,041 & 11,2 $\pm$ 0,4 & 0,884 $\pm$ 0,093 \\
    Traza & Tabla~II (4 IED) & Evento & 0,556 $\pm$ 0,018 & 8,6 $\pm$ 0,5 & 0,517 $\pm$ 0,058 \\
    Traza & IED con evidencia & Evento & 0,389 $\pm$ 0,050 & 12,0 $\pm$ 0,0 & 0,332 $\pm$ 0,227 \\
    Traza & Los 18 IED & Evento & 0,387 $\pm$ 0,031 & 12,0 $\pm$ 0,0 & 0,332 $\pm$ 0,227 \\
    \bottomrule
  \end{tabularx}
\end{table}

\begin{figure}[H]
  \centering
  \includegraphics[width=\textwidth]{figuras/comparacion}
  \caption{Comparación de todas las configuraciones evaluadas. Izquierda: \textit{recall} por clase y macro-F1. Derecha: fracción de eventos detectados y de falsas alarmas en operación normal}
  \label{fig:comparacion}
\end{figure}

La fila ``Traza, Tabla~II por clase, escenario'' es el planteamiento de~\cite{pacheco} trasladado a ventanas y evaluado por escenarios: los mismos IED, cada traza como muestra independiente y la etiqueta del escenario. Con ese protocolo el macro-F1 es de 0,575. Este valor no contradice el 100\,\% de la réplica; mide algo distinto. El 100\,\% se obtiene sobre 6 trazas de escenarios que la red ya conoce desde otros IED, mientras que 0,575 se obtiene sobre escenarios completos que la red no vio. El \textit{recall} de la clase Normal en esa fila es de 0,116 y las falsas alarmas de 0,884: el modelo detecta 11,2 de 12 eventos porque clasifica casi todas las ventanas como evento. Es la consecuencia de entrenarlo con ventanas idénticas a la operación normal etiquetadas como ataque.

El modelo extendido, en la primera fila, es la mejor configuración en las tres medidas. La comparación más limpia es con la fila ``Fusión, Tabla~II'', que difiere únicamente en el conjunto de IED: al pasar de 4 a 18 IED el macro-F1 sube de 0,628 a 0,756, los eventos detectados de 8,0 a 11,6 y las falsas alarmas bajan de 0,483 a 0,265. La Tabla~\ref{tab:semillas} muestra que la mejora no depende de la semilla: el peor resultado con 18 IED (0,68) supera al mejor con los 4 IED de referencia (0,65).

\begin{table}[H]
  \centering
  \caption{Macro-F1 y eventos detectados por semilla en las dos configuraciones centrales}
  \label{tab:semillas}
  \begin{tabular}{lccccc}
    \toprule
    Semilla & 0 & 1 & 2 & 3 & 4 \\
    \midrule
    Fusión, 18 IED   & 0,76 / 12 & 0,76 / 11 & 0,80 / 12 & 0,68 / 11 & 0,78 / 12 \\
    Fusión, Tabla~II & 0,62 / 8  & 0,65 / 9  & 0,64 / 7  & 0,62 / 8  & 0,61 / 8 \\
    \bottomrule
  \end{tabular}
\end{table}

\subsubsection{Desempeño por clase}

La Tabla~\ref{tab:clases} desglosa el resultado por clase y la Tabla~\ref{tab:confusion} presenta las matrices de confusión agregadas sobre las 5 semillas.

\begin{table}[H]
  \centering
  \caption{Desempeño por clase en modo fusión con etiquetado por evento. El \textit{recall} es la media entre semillas; la precisión se calcula sobre las predicciones agregadas de las 5 semillas}
  \label{tab:clases}
  \begin{tabular}{lcccc}
    \toprule
     & \multicolumn{2}{c}{18 IED} & \multicolumn{2}{c}{Tabla~II (4 IED)} \\
    \cmidrule(lr){2-3}\cmidrule(lr){4-5}
    Clase & \textit{Recall} & Precisión & \textit{Recall} & Precisión \\
    \midrule
    Normal       & 0,858 & 0,947 & 0,798 & 0,883 \\
    Perturbación & 0,867 & 0,965 & 0,667 & 0,722 \\
    Ataque       & 0,840 & 0,313 & 0,745 & 0,229 \\
    \midrule
    Exactitud    & \multicolumn{2}{c}{0,858} & \multicolumn{2}{c}{0,768} \\
    \bottomrule
  \end{tabular}
\end{table}

\begin{table}[H]
  \centering
  \caption{Matrices de confusión agregadas sobre 5 semillas (número de ventanas). Filas: clase real. Columnas: clase predicha. El total difiere entre configuraciones porque la duración común de las capturas depende de los IED incluidos}
  \label{tab:confusion}
  \begin{tabular}{lcccccc}
    \toprule
     & \multicolumn{3}{c}{18 IED} & \multicolumn{3}{c}{Tabla~II (4 IED)} \\
    \cmidrule(lr){2-4}\cmidrule(lr){5-7}
    Real & Normal & Perturb. & Ataque & Normal & Perturb. & Ataque \\
    \midrule
    Normal       & 879 & 9   & 137 & 838 & 77  & 135 \\
    Perturbación & 37  & 247 & 1   & 97  & 200 & 3 \\
    Ataque       & 12  & 0   & 63  & 14  & 0   & 41 \\
    \bottomrule
  \end{tabular}
\end{table}

Con 18 IED la confusión entre operación normal y perturbación casi desaparece: las ventanas normales clasificadas como perturbación bajan de 77 a 9 y las perturbaciones clasificadas como normales de 97 a 37. Además, el modelo extendido prácticamente no confunde perturbaciones con ataques (1 ventana de 285), que es la distinción de mayor interés operativo.

El punto débil es la precisión de la clase Ataque, de 0,313. El modelo reconoce el 84\,\% de las ventanas de ataque, pero de cada tres ventanas que señala como ataque, dos son normales. Esas 137 ventanas normales clasificadas como ataque se mantienen con cualquier conjunto de IED (135 con la Tabla~II), lo que indica que su origen no está en la selección de IED. La Sección~\ref{sec:falsas} muestra que se concentran en una zona específica de las capturas.

\subsubsection{Detección por escenario}

La Tabla~\ref{tab:escenario} indica en qué fracción de las 5 semillas se detecta cada evento.

\begin{table}[H]
  \centering
  \caption{Fracción de semillas en que se detecta cada evento (modo fusión, etiquetado por evento)}
  \label{tab:escenario}
  \begin{tabular}{lccc}
    \toprule
    Escenario & 18 IED & Tabla~II (4 IED) & Tabla~II más LIED11 \\
    \midrule
    Ataque compuesto           & 1,0 & 0,0 & 1,0 \\
    DM/AS1                     & 1,0 & 1,0 & 1,0 \\
    DM/AS2                     & 1,0 & 0,0 & 1,0 \\
    DM/AS3                     & 1,0 & 0,2 & 1,0 \\
    DoS/AS1                    & 1,0 & 1,0 & 1,0 \\
    MS/AS1, MS/AS2 y MS/AS3    & 1,0 & 1,0 & 1,0 \\
    MS/AS4                     & 1,0 & 0,8 & 1,0 \\
    Falla de interruptor       & 1,0 & 1,0 & 1,0 \\
    Protección de barra        & 1,0 & 1,0 & 1,0 \\
    Baja frecuencia            & 0,6 & 0,0 & 0,0 \\
    \bottomrule
  \end{tabular}
\end{table}

El resultado coincide con lo que anticipa el mapa de evidencia. Con los cuatro IED de la Tabla~II, el ataque compuesto y DM/AS2 no se detectan con ninguna semilla, porque esos IED no contienen ningún rastro de ellos. Añadir únicamente LIED11 los recupera en las 5 semillas y deja cubiertos los 9 ataques. La baja frecuencia, en cambio, solo se detecta con los 18 IED, y en 3 de 5 semillas: es el evento más inestable, porque es el único escenario de su tipo y su rasgo distintivo aparece en IED que no participan en ningún otro evento.

De estos resultados se extraen tres conclusiones parciales:
\begin{itemize}
  \item \textbf{LIED11 recupera los ataques que la línea base no puede ver.} Es la contribución más directa de mirar fuera de la Tabla~II.
  \item \textbf{El resto de la subestación aporta en la operación normal y en la baja frecuencia.} Con 5 IED (Tabla~II más LIED11) la captura con carga variable se sigue confundiendo con un evento en el 87\,\% de sus ventanas; con 18 IED la cifra baja a 34\,\%. Ver la misma variación de carga en toda la subestación le permite a la red reconocerla como operación normal.
  \item \textbf{Seleccionar los IED por evidencia no mejora respecto a usarlos todos.} El conjunto de IED con evidencia coincide con los 18 en 13 de los 14 pliegues. Solo difiere cuando se deja fuera la baja frecuencia, y en ese pliegue excluye precisamente los IED que la registran, porque en los escenarios de entrenamiento no mostraron evidencia.
\end{itemize}

\subsubsection{Efecto de la forma de combinar los IED}

Las dos últimas filas de la Tabla~\ref{tab:resultados} muestran que añadir IED como muestras independientes empeora el resultado: con los 18 IED en modo traza el macro-F1 cae a 0,387, por debajo de la línea base de 4 IED. El modo traza detecta los 12 eventos, pero a costa de un \textit{recall} de perturbación de 0,50. La razón es que la mayoría de las ventanas individuales no contienen el evento, y cuando lo contienen la red no puede saber qué observan los demás IED en ese instante. La misma información, presentada como canales simultáneos, produce el mejor resultado. La conclusión es que el beneficio no proviene de disponer de más datos, sino de que la red observe los IED de forma conjunta y alineada en el tiempo.

\subsection{Aporte individual de cada IED}

La Fig.~\ref{fig:ranking} muestra el desempeño de 18 clasificadores entrenados cada uno con un solo IED, y la Tabla~\ref{tab:ranking} resume los eventos que detecta cada uno.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.95\textwidth]{figuras/ranking_ied}
  \caption{Desempeño con un solo IED: eventos detectados y \textit{recall} por clase (media $\pm$ desviación estándar entre 5 semillas). En negrita, los IED de la Tabla~II de~\cite{pacheco}}
  \label{fig:ranking}
\end{figure}

\begin{table}[H]
  \centering
  \caption{Eventos detectados por los clasificadores de un solo IED}
  \label{tab:ranking}
  \footnotesize
  \begin{tabularx}{\textwidth}{@{}p{4.4cm}cX@{}}
    \toprule
    IED & Eventos (de 12) & Ataques detectados en la mayoría de las semillas \\
    \midrule
    LIED10 & 8,8 $\pm$ 0,4 & DM/AS1, DoS/AS1 y MS/AS1 a MS/AS4 \\
    LIED12 & 6,4 $\pm$ 0,5 & DoS/AS1 y MS/AS1 a MS/AS3 \\
    LIED11 & 5,8 $\pm$ 0,4 & Ataque compuesto, DM/AS2 y DM/AS3 \\
    LIED30, TIED13 y LIED41 & 3,0 & Ninguno \\
    LIED32 & 2,6 $\pm$ 0,5 & Ninguno \\
    TIED23, LIED40, LIED20, LIED21, BIED100 y LIED22 & 2,0 & Ninguno \\
    LIED33, LIED42 y LIED43 & 0,4 $\pm$ 0,5 & Ninguno \\
    UFIED y LIED31 & 0,0 & Ninguno \\
    \bottomrule
  \end{tabularx}
\end{table}

Solo LIED10, LIED12 y LIED11 detectan ataques, y entre los tres cubren los 9; LIED10 y LIED12 cubren 6. Los otros dos IED de la Tabla~II aportan poco por separado: LIED22 contiene evidencia de DM/AS3 pero no logra detectarlo por sí solo, y LIED21 detecta las mismas dos perturbaciones que LIED20, LIED40 o TIED23. Los IED que registran la baja frecuencia casi no detectan nada cuando se usan de forma aislada, porque al dejar fuera ese escenario nunca vieron un evento durante el entrenamiento; su valor aparece en el modo fusión.

\subsection{Falsas alarmas y límites del dataset}\label{sec:falsas}

Las falsas alarmas del modelo extendido no se distribuyen de manera uniforme. La Tabla~\ref{tab:posicion} las separa según la posición de la ventana dentro de la captura.

\begin{table}[H]
  \centering
  \caption{Fracción de ventanas normales clasificadas como evento, según la captura y la posición de la ventana}
  \label{tab:posicion}
  \footnotesize
  \begin{tabular}{lcccc}
    \toprule
     & \multicolumn{2}{c}{Sin carga variable} & \multicolumn{2}{c}{Con carga variable} \\
    \cmidrule(lr){2-3}\cmidrule(lr){4-5}
    Configuración & 0--70~s & $>$ 70~s & 0--70~s & $>$ 70~s \\
    \midrule
    Fusión, 18 IED               & 0,93 & 0,06 & 0,93 & 0,24 \\
    Fusión, Tabla~II más LIED11  & 0,93 & 0,02 & 0,73 & 0,89 \\
    Fusión, Tabla~II             & 0,53 & 0,01 & 0,73 & 0,90 \\
    Traza, Tabla~II              & 0,85 & 0,02 & 0,80 & 0,90 \\
    Traza, Tabla~II por clase y etiquetado por escenario & 0,40 & 0,98 & 0,60 & 0,93 \\
    \bottomrule
  \end{tabular}
\end{table}

En el modelo extendido, casi todas las ventanas que tocan los primeros 70~s de una captura normal se clasifican como ataque (0,93), mientras que fuera de esa zona las falsas alarmas son de 0,06 sin carga variable y de 0,24 con carga variable. Dos propiedades del dataset lo explican:
\begin{itemize}
  \item \textbf{Todos los eventos ocurren al inicio de la captura.} Los ataques se sitúan entre los segundos 10 y 66, salvo la segunda parte de DM/AS3, y las perturbaciones cerca del segundo 10.
  \item \textbf{Las 14 capturas reproducen la misma secuencia de corrientes.} Los ataques se generaron a partir de la captura normal~\cite{datasetgit}, de modo que las corrientes coinciden segundo a segundo, incluido el ruido de medición. La ventana inicial de una captura normal es casi idéntica a la ventana que contiene el ataque en cada captura de ataque, salvo por el paquete inyectado.
\end{itemize}

Durante el entrenamiento la red ve entonces ocho o nueve ventanas iniciales etiquetadas como ataque y una o dos casi iguales etiquetadas como normales, y aprende a asociar el inicio de la captura con un ataque. Además, en la representación absoluta \textit{sqNum} crece de 0 a cerca de 600 a lo largo de la captura y le indica a la red en qué parte de ella se encuentra la ventana. Este es un caso de aprendizaje por atajos~\cite{geirhos2020}.

Para comprobar si el problema estaba en la representación, se repitió el experimento con las dos variantes que eliminan la información de posición (Tabla~\ref{tab:representacion}).

\begin{table}[H]
  \centering
  \caption{Efecto de la representación en modo fusión con 18 IED}
  \label{tab:representacion}
  \footnotesize
  \begin{tabular}{lccccc}
    \toprule
    Representación & Macro-F1 & Eventos & Falsas alarmas & Sin carga variable, $>$ 70~s & Con carga variable, $>$ 70~s \\
    \midrule
    Absoluta    & 0,756 $\pm$ 0,045 & 11,6 & 0,27 & 0,06 & 0,24 \\
    Diferencial & 0,639 $\pm$ 0,034 & 10,4 & 0,46 & 0,05 & 0,82 \\
    Invariante  & 0,702 $\pm$ 0,039 & 10,8 & 0,38 & 0,06 & 0,58 \\
    \bottomrule
  \end{tabular}
\end{table}

Ninguna de las dos mejora el resultado. Las primeras ventanas se siguen clasificando como ataque, lo que indica que la ambigüedad está en los datos y no en la forma de representarlos. Además, sin el valor absoluto de \textit{sqNum} la red se apoya más en las corrientes y confunde con mayor frecuencia la carga variable con un evento. Se mantuvo, por tanto, la representación absoluta.

La lectura de estos resultados es que las falsas alarmas restantes señalan un límite del dataset más que un defecto del modelo multi-IED: con estas capturas, ningún clasificador puede separar con seguridad una ventana inicial normal de otra que solo difiere en un paquete inyectado, y el etiquetado por escenario de la línea base oculta el problema en lugar de resolverlo. La precisión de la clase Ataque reportada en la Tabla~\ref{tab:clases} debe interpretarse a la luz de este límite.

\subsection{Efecto del tamaño de la ventana}

\begin{table}[H]
  \centering
  \caption{Efecto del tamaño de la ventana en modo fusión con 18 IED}
  \label{tab:ventana}
  \begin{tabular}{lccc}
    \toprule
    Ventana y paso & Macro-F1 & Eventos detectados & Falsas alarmas en Normal \\
    \midrule
    30~s, paso 15~s  & 0,722 $\pm$ 0,057 & 11,6 & 0,466 $\pm$ 0,085 \\
    60~s, paso 30~s  & 0,756 $\pm$ 0,045 & 11,6 & 0,265 $\pm$ 0,068 \\
    120~s, paso 60~s & 0,757 $\pm$ 0,057 & 11,6 & 0,578 $\pm$ 0,030 \\
    \bottomrule
  \end{tabular}
\end{table}

La detección no depende del tamaño de la ventana, pero las falsas alarmas sí (Tabla~\ref{tab:ventana}). Con 30~s hay más ventanas iniciales ambiguas, y con 120~s una sola ventana cubre casi toda la zona de eventos. La ventana de 60~s es el mejor compromiso. Cabe anotar que es, además, un intervalo de observación más corto que el de la línea base, cuyos 700 paquetes equivalen a cerca de 233~s de captura.

\subsection{Discusión}

Los resultados responden la pregunta del proyecto de forma afirmativa y con una condición. Los IED que la línea base no considera sí contienen información relevante: LIED11 es indispensable para tres ataques, y el resto de la subestación permite separar la perturbación de la operación normal, reconocer la carga variable y detectar la baja frecuencia. La condición es la forma de usarlos: deben presentarse a la red de manera conjunta, alineados en una rejilla temporal común. Esto coincide con la dirección que señala la literatura sobre detección en subestaciones, que encuentra insuficiente el análisis aislado de paquetes o dispositivos~\cite{wang2022,semertzis2024}, y con el trabajo futuro propuesto en el artículo de referencia~\cite{pacheco}.

El trabajo también muestra que la forma de evaluar pesa tanto como el modelo. La misma arquitectura obtiene 100\,\% con una partición aleatoria de 29 trazas y 0,575 de macro-F1 cuando se le pide generalizar a escenarios completos. Ninguna de las dos cifras es incorrecta, pero solo la segunda estima el comportamiento ante un evento que no se ha visto antes, que es la situación de uso real.

Las limitaciones del estudio son las siguientes:
\begin{itemize}
  \item \textbf{Un solo escenario por tipo de evento y dos capturas normales.} En cada pliegue la red debe reconocer un evento que nunca vio. La prueba es exigente a propósito, pero las desviaciones estándar son apreciables y el número de ventanas de ataque es pequeño (15 por semilla).
  \item \textbf{Precisión baja en la clase Ataque.} Por la razón expuesta en la Sección~\ref{sec:falsas}, la mayoría de las alertas de ataque corresponden a ventanas iniciales de capturas normales. Con este dataset no es posible establecer cuál sería la tasa de falsas alarmas en una operación prolongada.
  \item \textbf{Detección inestable de la baja frecuencia.} Se detecta en 3 de 5 semillas.
  \item \textbf{Un único dataset, simulado.} Los resultados corresponden a la subestación de Biswas \textit{et al.}~\cite{biswas2019}. La generalización a otra topología o a tráfico de equipos reales queda por verificar. En particular, el modelo de fusión está ligado al número y al orden de los IED con que se entrenó.
  \item \textbf{Latencia.} Una ventana de 60~s con paso de 30~s es adecuada para supervisión y análisis posterior al evento, no para funciones con los tiempos de actuación de una protección.
  \item \textbf{Reconstrucción de la línea base.} Las 29 muestras y la semilla de la réplica son una reconstrucción, porque el artículo no las publica.
\end{itemize}


% =====================================================================
%  6. CONCLUSIONES
% =====================================================================
\newpage
\section{CONCLUSIONES}

Este proyecto partió del clasificador LSTM de eventos GOOSE de Pacheco \textit{et al.}~\cite{pacheco} y lo extendió para usar la información de todos los IED de la subestación. Las conclusiones son las siguientes.

\begin{enumerate}[label=\arabic*.]
  \item \textbf{La línea base se reprodujo.} Con la arquitectura, las variables y el protocolo publicados se obtuvo el 100\,\% de exactitud de validación sobre 6 muestras y se regeneraron las figuras del artículo. La réplica muestra también que ese valor depende de la partición aleatoria: otras semillas dan entre 50\,\% y 83\,\%, y la forma de la curva de índice inicial no coincide con la publicada.

  \item \textbf{Los ataques del dataset son observables desde muy pocos IED, y no todos están en la línea base.} Solo LIED10, LIED11, LIED12 y LIED22 registran algún ataque. Con los IED que la línea base usa para la clase Ataque, tres de los nueve escenarios de ataque no dejan ningún rastro, y dos de ellos solo son visibles en LIED11. De los 57 pares de escenario e IED con evidencia de un evento, 35 están fuera de la selección de referencia.

  \item \textbf{Usar los 18 IED mejora el clasificador en todas las medidas.} Bajo el mismo protocolo de validación por escenarios, el modelo extendido pasa de 0,63 a 0,76 de macro-F1, de 8,0 a 11,6 eventos detectados de 12 y de 0,48 a 0,27 de falsas alarmas en operación normal, frente al mismo modelo con los 4 IED de referencia. La mejora se mantiene en las 5 semillas.

  \item \textbf{La forma de combinar los IED es determinante.} Presentar los IED lado a lado en una rejilla temporal común, de modo que la red observe la subestación completa en cada instante, es lo que produce la mejora. Añadir los mismos IED como muestras independientes reduce el macro-F1 a 0,39, por debajo de la línea base.

  \item \textbf{La arquitectura no fue el factor limitante.} Todos los resultados se obtuvieron con la red de la línea base. Los cambios que explican la diferencia están en los datos de entrada, en el etiquetado por evento y en el protocolo de evaluación.

  \item \textbf{El dataset impone un límite.} Las falsas alarmas restantes se concentran en los primeros 70~s de las capturas normales, porque todos los eventos ocurren al inicio y todas las capturas comparten la misma secuencia de corrientes. Este límite explica la baja precisión de la clase Ataque y afecta a cualquier clasificador entrenado con estos datos.
\end{enumerate}

Como configuración recomendada queda la fusión de los 18 IED, con etiquetado por evento, representación absoluta y ventanas de 60~s con paso de 30~s. Si fuera necesario limitar el número de IED supervisados, la selección de referencia más LIED11 detecta los 9 ataques, aunque con más falsas alarmas cuando la carga varía.

Como trabajo futuro se proponen cuatro líneas. La primera es generar un conjunto de datos en el que los eventos ocurran en instantes distintos y las capturas tengan ruido independiente, lo que permitiría medir la tasa real de falsas alarmas; un banco \textit{hardware-in-the-loop} con equipos comerciales, como el descrito en~\cite{pacheco,tovar2024}, es un medio adecuado para ello. La segunda es evaluar arquitecturas que incorporen la topología de la subestación, de modo que el modelo no dependa del número ni del orden de los IED. La tercera es reducir la latencia de decisión con ventanas más cortas y un esquema de inferencia continua. La cuarta es combinar en un mismo clasificador la información de GOOSE con la de \textit{Sampled Values}, uniendo las dos líneas de trabajo del artículo de referencia.


% =====================================================================
%  7. AGRADECIMIENTOS
% =====================================================================
\newpage
\section{AGRADECIMIENTOS}

% BORRADOR: personalizar este párrafo.
Agradezco al profesor Felipe Forero Rodríguez por su asesoría y por su disposición permanente durante el desarrollo de este proyecto. A los autores del trabajo de referencia, cuyo artículo fue el punto de partida de este estudio. Y a los autores del dataset público utilizado, por ponerlo a disposición de la comunidad.


% =====================================================================
%  8. REFERENCIAS  (formato IEEE)
% =====================================================================
\renewcommand{\refname}{Referencias}
\makeatletter
\renewcommand{\@biblabel}[1]{[#1]}
\makeatother

\newpage
\section{REFERENCIAS}
\begingroup
\renewcommand{\section}[2]{}% evita que thebibliography repita el título
\begin{thebibliography}{99}
  \small
  \bibitem{iec61850_8_1} \textit{Communication Networks and Systems for Power Utility Automation---Part 8-1: Specific Communication Service Mapping (SCSM)---Mappings to MMS (ISO 9506-1 and ISO 9506-2) and to ISO/IEC 8802-3}, IEC 61850-8-1:2011, International Electrotechnical Commission, Geneva, Switzerland, 2011.
  \bibitem{aftab2020} M. A. Aftab, S. M. S. Hussain, I. Ali, and T. S. Ustun, ``IEC 61850 based substation automation system: A survey,'' \textit{Int. J. Electr. Power Energy Syst.}, vol. 120, Art. no. 106008, 2020, doi: \href{https://doi.org/10.1016/j.ijepes.2020.106008}{\nolinkurl{10.1016/j.ijepes.2020.106008}}.
  \bibitem{hoyos2012} J. Hoyos, M. Dehus, and T. X. Brown, ``Exploiting the GOOSE protocol: A practical attack on cyber-infrastructure,'' in \textit{Proc. 2012 IEEE Globecom Workshops}, Anaheim, CA, USA, Dec. 2012, pp. 1508--1513, doi: \href{https://doi.org/10.1109/GLOCOMW.2012.6477809}{\nolinkurl{10.1109/GLOCOMW.2012.6477809}}.
  \bibitem{reda2021} H. T. Reda, B. Ray, P. Peidaee, A. Anwar, A. Mahmood, A. Kalam, and N. Islam, ``Vulnerability and impact analysis of the IEC 61850 GOOSE protocol in the smart grid,'' \textit{Sensors}, vol. 21, no. 4, Art. no. 1554, Feb. 2021, doi: \href{https://doi.org/10.3390/s21041554}{\nolinkurl{10.3390/s21041554}}.
  \bibitem{hussain2020} S. M. S. Hussain, T. S. Ustun, and A. Kalam, ``A review of IEC 62351 security mechanisms for IEC 61850 message exchanges,'' \textit{IEEE Trans. Ind. Informat.}, vol. 16, no. 9, pp. 5643--5654, Sep. 2020, doi: \href{https://doi.org/10.1109/TII.2019.2956734}{\nolinkurl{10.1109/TII.2019.2956734}}.
  \bibitem{abunassar2024} A. Abu Nassar and W. G. Morsi, ``Detection of cyber-attacks and power disturbances in smart digital substations using continuous wavelet transform and convolution neural networks,'' \textit{Electr. Power Syst. Res.}, vol. 229, Art. no. 110157, 2024, doi: \href{https://doi.org/10.1016/j.epsr.2024.110157}{\nolinkurl{10.1016/j.epsr.2024.110157}}.
  \bibitem{pacheco} J. P. Pacheco Pérez, J. A. Tovar Lozada, F. Forero Rodríguez, and G. A. Ramos López, ``LSTM-based approach for operational, fault and cyberattack events classification in digital substations: Frequency and waveform applications,'' in \textit{Proc. 2025 IEEE/IAS 61st Ind. Commer. Power Syst. Tech. Conf. (I\&CPS)}, Montreal, QC, Canada, May 2025, doi: \href{https://doi.org/10.1109/ICPS64254.2025.11030370}{\nolinkurl{10.1109/ICPS64254.2025.11030370}}.
  \bibitem{biswas2019} P. P. Biswas, H. C. Tan, Q. Zhu, Y. Li, D. Mashima, and B. Chen, ``A synthesized dataset for cybersecurity study of IEC 61850 based substation,'' in \textit{Proc. 2019 IEEE Int. Conf. Commun., Control, Comput. Technol. Smart Grids (SmartGridComm)}, Oct. 2019, pp. 1--7, doi: \href{https://doi.org/10.1109/SmartGridComm.2019.8909783}{\nolinkurl{10.1109/SmartGridComm.2019.8909783}}.
  \bibitem{datasetgit} smartgridadsc, \textit{IEC61850SecurityDataset}. GitHub. [En línea]. Disponible en: \url{https://github.com/smartgridadsc/IEC61850SecurityDataset}. Consultado: 16-nov-2026.
  \bibitem{tovar2024} J. A. Tovar Lozada, F. Forero Rodríguez, L. F. Giraldo Trujillo, and G. A. Ramos López, ``Sampled values-based LSTM model application for fault classification and location,'' in \textit{Proc. 2024 IEEE Ind. Appl. Soc. Annu. Meeting (IAS)}, Phoenix, AZ, USA, Oct. 2024, doi: \href{https://doi.org/10.1109/IAS55788.2024.11023667}{\nolinkurl{10.1109/IAS55788.2024.11023667}}.
  \bibitem{iec61850_5} \textit{Communication Networks and Systems for Power Utility Automation---Part 5: Communication Requirements for Functions and Device Models}, IEC 61850-5:2013, International Electrotechnical Commission, Geneva, Switzerland, 2013.
  \bibitem{youssef2016} T. A. Youssef, M. El Hariri, N. Bugay, and O. A. Mohammed, ``IEC 61850: Technology standards and cyber-threats,'' in \textit{Proc. 2016 IEEE 16th Int. Conf. Environ. Electr. Eng. (EEEIC)}, 2016, pp. 1--6, doi: \href{https://doi.org/10.1109/EEEIC.2016.7555647}{\nolinkurl{10.1109/EEEIC.2016.7555647}}.
  \bibitem{wright2018} J. G. Wright and S. D. Wolthusen, ``Stealthy injection attacks against IEC61850's GOOSE messaging service,'' in \textit{Proc. 2018 IEEE PES Innov. Smart Grid Technol. Conf. Europe (ISGT-Europe)}, 2018, pp. 1--6, doi: \href{https://doi.org/10.1109/ISGTEurope.2018.8571518}{\nolinkurl{10.1109/ISGTEurope.2018.8571518}}.
  \bibitem{iec62351_6} \textit{Power Systems Management and Associated Information Exchange---Data and Communications Security---Part 6: Security for IEC 61850}, IEC 62351-6:2020, International Electrotechnical Commission, Geneva, Switzerland, 2020.
  \bibitem{quincozes2021} S. E. Quincozes, C. Albuquerque, D. Passos, and D. Mossé, ``A survey on intrusion detection and prevention systems in digital substations,'' \textit{Comput. Netw.}, vol. 184, Art. no. 107679, 2021, doi: \href{https://doi.org/10.1016/j.comnet.2020.107679}{\nolinkurl{10.1016/j.comnet.2020.107679}}.
  \bibitem{premaratne2010} U. K. Premaratne, J. Samarabandu, T. S. Sidhu, R. Beresh, and J.-C. Tan, ``An intrusion detection system for IEC61850 automated substations,'' \textit{IEEE Trans. Power Del.}, vol. 25, no. 4, pp. 2376--2383, Oct. 2010, doi: \href{https://doi.org/10.1109/TPWRD.2010.2050076}{\nolinkurl{10.1109/TPWRD.2010.2050076}}.
  \bibitem{hong2014} J. Hong, C.-C. Liu, and M. Govindarasu, ``Integrated anomaly detection for cyber security of the substations,'' \textit{IEEE Trans. Smart Grid}, vol. 5, no. 4, pp. 1643--1653, Jul. 2014, doi: \href{https://doi.org/10.1109/TSG.2013.2294473}{\nolinkurl{10.1109/TSG.2013.2294473}}.
  \bibitem{ustun2021goose} T. S. Ustun, S. M. S. Hussain, A. Ulutas, A. Onen, M. M. Roomi, and D. Mashima, ``Machine learning-based intrusion detection for achieving cybersecurity in smart grids using IEC 61850 GOOSE messages,'' \textit{Symmetry}, vol. 13, no. 5, Art. no. 826, May 2021, doi: \href{https://doi.org/10.3390/sym13050826}{\nolinkurl{10.3390/sym13050826}}.
  \bibitem{ustun2021sv} T. S. Ustun, S. M. S. Hussain, L. Yavuz, and A. Onen, ``Artificial intelligence based intrusion detection system for IEC 61850 sampled values under symmetric and asymmetric faults,'' \textit{IEEE Access}, vol. 9, pp. 56486--56495, 2021, doi: \href{https://doi.org/10.1109/ACCESS.2021.3071141}{\nolinkurl{10.1109/ACCESS.2021.3071141}}.
  \bibitem{malik2022} H. Malik, M. A. Alotaibi, and A. Almutairi, ``Cyberattacks identification in IEC 61850 based substation using proximal support vector machine,'' \textit{J. Intell. Fuzzy Syst.}, vol. 42, no. 2, pp. 1213--1222, 2022, doi: \href{https://doi.org/10.3233/JIFS-189783}{\nolinkurl{10.3233/JIFS-189783}}.
  \bibitem{elbez2020} G. Elbez, H. B. Keller, A. Bohara, K. Nahrstedt, and V. Hagenmeyer, ``Detection of DoS attacks using ARFIMA modeling of GOOSE communication in IEC 61850 substations,'' \textit{Energies}, vol. 13, no. 19, Art. no. 5176, 2020, doi: \href{https://doi.org/10.3390/en13195176}{\nolinkurl{10.3390/en13195176}}.
  \bibitem{elbez2024} G. Elbez, K. Nahrstedt, and V. Hagenmeyer, ``Early attack detection for securing GOOSE network traffic,'' \textit{IEEE Trans. Smart Grid}, vol. 15, no. 1, pp. 899--910, Jan. 2024, doi: \href{https://doi.org/10.1109/TSG.2023.3272749}{\nolinkurl{10.1109/TSG.2023.3272749}}.
  \bibitem{nhung2024} H. Nhung-Nguyen, M. Girdhar, Y.-H. Kim, and J. Hong, ``Machine-learning-based anomaly detection for GOOSE in digital substations,'' \textit{Energies}, vol. 17, no. 15, Art. no. 3745, 2024, doi: \href{https://doi.org/10.3390/en17153745}{\nolinkurl{10.3390/en17153745}}.
  \bibitem{fernando2025} T. Fernando, G. Ramachandran, M. Vilathgamuwa, and D. Jayalath, ``Anomaly detection for GOOSE spoofing attacks in digital substations using deep learning models: A DNN and LSTM approach,'' \textit{IEEE Access}, vol. 13, pp. 129709--129720, 2025, doi: \href{https://doi.org/10.1109/ACCESS.2025.3591695}{\nolinkurl{10.1109/ACCESS.2025.3591695}}.
  \bibitem{wang2022} X. Wang, C. Fidge, G. Nourbakhsh, E. Foo, Z. Jadidi, and C. Li, ``Anomaly detection for insider attacks from untrusted intelligent electronic devices in substation automation systems,'' \textit{IEEE Access}, vol. 10, pp. 6629--6649, 2022, doi: \href{https://doi.org/10.1109/ACCESS.2022.3142022}{\nolinkurl{10.1109/ACCESS.2022.3142022}}.
  \bibitem{semertzis2024} I. Semertzis, H. Goyel, V. S. Rajkumar, A. Presekal, A. Stefanov, and P. Palensky, ``Towards real-time distinction of power system faults and cyber attacks on digital substations using cyber-physical event correlation,'' in \textit{Proc. 2024 12th Workshop Model. Simul. Cyber-Phys. Energy Syst. (MSCPES)}, 2024, doi: \href{https://doi.org/10.1109/MSCPES62135.2024.10542753}{\nolinkurl{10.1109/MSCPES62135.2024.10542753}}.
  \bibitem{quincozes2024} V. E. Quincozes, S. E. Quincozes, D. Passos, C. Albuquerque, and D. Mossé, ``Towards feature engineering for intrusion detection in IEC--61850 communication networks,'' \textit{Ann. Telecommun.}, vol. 79, no. 7--8, pp. 537--551, 2024, doi: \href{https://doi.org/10.1007/s12243-024-01011-x}{\nolinkurl{10.1007/s12243-024-01011-x}}.
  \bibitem{hochreiter1997} S. Hochreiter and J. Schmidhuber, ``Long short-term memory,'' \textit{Neural Comput.}, vol. 9, no. 8, pp. 1735--1780, Nov. 1997, doi: \href{https://doi.org/10.1162/neco.1997.9.8.1735}{\nolinkurl{10.1162/neco.1997.9.8.1735}}.
  \bibitem{greff2017} K. Greff, R. K. Srivastava, J. Koutník, B. R. Steunebrink, and J. Schmidhuber, ``LSTM: A search space odyssey,'' \textit{IEEE Trans. Neural Netw. Learn. Syst.}, vol. 28, no. 10, pp. 2222--2232, Oct. 2017, doi: \href{https://doi.org/10.1109/TNNLS.2016.2582924}{\nolinkurl{10.1109/TNNLS.2016.2582924}}.
  \bibitem{ismailfawaz2019} H. Ismail Fawaz, G. Forestier, J. Weber, L. Idoumghar, and P.-A. Muller, ``Deep learning for time series classification: A review,'' \textit{Data Min. Knowl. Discov.}, vol. 33, no. 4, pp. 917--963, Jul. 2019, doi: \href{https://doi.org/10.1007/s10618-019-00619-1}{\nolinkurl{10.1007/s10618-019-00619-1}}.
  \bibitem{kingma2015} D. P. Kingma and J. Ba, ``Adam: A method for stochastic optimization,'' in \textit{Proc. 3rd Int. Conf. Learn. Represent. (ICLR)}, San Diego, CA, USA, May 2015, doi: \href{https://doi.org/10.48550/arXiv.1412.6980}{\nolinkurl{10.48550/arXiv.1412.6980}}.
  \bibitem{srivastava2014} N. Srivastava, G. Hinton, A. Krizhevsky, I. Sutskever, and R. Salakhutdinov, ``Dropout: A simple way to prevent neural networks from overfitting,'' \textit{J. Mach. Learn. Res.}, vol. 15, no. 56, pp. 1929--1958, 2014.
  \bibitem{baltrusaitis2019} T. Baltrušaitis, C. Ahuja, and L.-P. Morency, ``Multimodal machine learning: A survey and taxonomy,'' \textit{IEEE Trans. Pattern Anal. Mach. Intell.}, vol. 41, no. 2, pp. 423--443, Feb. 2019, doi: \href{https://doi.org/10.1109/TPAMI.2018.2798607}{\nolinkurl{10.1109/TPAMI.2018.2798607}}.
  \bibitem{sokolova2009} M. Sokolova and G. Lapalme, ``A systematic analysis of performance measures for classification tasks,'' \textit{Inf. Process. Manag.}, vol. 45, no. 4, pp. 427--437, Jul. 2009, doi: \href{https://doi.org/10.1016/j.ipm.2009.03.002}{\nolinkurl{10.1016/j.ipm.2009.03.002}}.
  \bibitem{roberts2017} D. R. Roberts \textit{et al.}, ``Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure,'' \textit{Ecography}, vol. 40, no. 8, pp. 913--929, Aug. 2017, doi: \href{https://doi.org/10.1111/ecog.02881}{\nolinkurl{10.1111/ecog.02881}}.
  \bibitem{kaufman2012} S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, ``Leakage in data mining: Formulation, detection, and avoidance,'' \textit{ACM Trans. Knowl. Discov. Data}, vol. 6, no. 4, Dec. 2012, doi: \href{https://doi.org/10.1145/2382577.2382579}{\nolinkurl{10.1145/2382577.2382579}}.
  \bibitem{geirhos2020} R. Geirhos \textit{et al.}, ``Shortcut learning in deep neural networks,'' \textit{Nat. Mach. Intell.}, vol. 2, no. 11, pp. 665--673, Nov. 2020, doi: \href{https://doi.org/10.1038/s42256-020-00257-z}{\nolinkurl{10.1038/s42256-020-00257-z}}.
  \bibitem{bouthillier2021} X. Bouthillier \textit{et al.}, ``Accounting for variance in machine learning benchmarks,'' in \textit{Proc. Mach. Learn. Syst. (MLSys)}, vol. 3, 2021, doi: \href{https://doi.org/10.48550/arXiv.2103.03098}{\nolinkurl{10.48550/arXiv.2103.03098}}.
  \bibitem{scapy} P. Biondi and the Scapy community, \textit{Scapy: Packet crafting for Python}. [En línea]. Disponible en: \url{https://scapy.net}. Consultado: 16-nov-2026.
  \bibitem{abadi2016} M. Abadi \textit{et al.}, ``TensorFlow: A system for large-scale machine learning,'' in \textit{Proc. 12th USENIX Symp. Oper. Syst. Design Implement. (OSDI)}, Savannah, GA, USA, Nov. 2016, pp. 265--283.
\end{thebibliography}
\endgroup

\end{document}
````
