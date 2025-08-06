# c1shell.py compiler 
import sys, time 

class Token:
   def __init__(self, line, column, category, lexeme):
      self.line = line         # source program line number of the token
      self.column = column     # source program column in which token starts
      self.category = category # category of the token
      self.lexeme = lexeme     # token in string form

# global variables 
outfile = None     # output (i.e., asm lang program) file
source = ''        # receives entire source program
sourceindex = 0    # index into the source code in source
line = 0           # current line number 
column = 0         # current column number
tokenlist = []     # list of tokens produced by tokenizer
tokenindex = -1    # index into tokens list
token = None       # current token
prevchar = '\n'    # '\n' in prevchar signals start of new line
blankline = True
symbol = []        # list of variable names
value = []
tempcount = 0      # sequence number for temp asm variables
segmentoDatos = []
segmentoCodigo = []

# constants
EOF           = 0      # end of file
PRINT         = 1      # 'print' keyword
UNSIGNEDINT   = 2      # unsigned integer
NAME          = 3      # identifier that is not a keyword
ASSIGNOP      = 4      # '=' assignment operator
LEFTPAREN     = 5      # '('
RIGHTPAREN    = 6      # ')'
PLUS          = 7      # '+'
MINUS         = 8      # '-'
TIMES         = 9      # '*'
NEWLINE       = 10     # end of line
ERROR         = 11     # if not any of the above, then error
#Los siguientes se agregan según solicitud del proyecto programado:
# Parte 1: Análisis Léxico
POWER         = 12 
DIV           = 13
IF            = 14
GT            = 15
LT            = 16
BEGINBLOCK    = 17
ENDBLOCK      = 18
STRING        = 19


# displayable names for each token category
catnames = ['EOF', 'PRINT', 'UNSIGNEDINT', 'NAME', 'ASSIGNOP',
            'LEFTPAREN', 'RIGHTPAREN', 'PLUS', 'MINUS',
            'TIMES', 'NEWLINE', 'ERROR','POWER', 'DIV', 'IF', 'GT', 'LT', 'BEGINBLOCK', 'ENDBLOCK','STRING']
#Se agregaron mas nombres arribas

# keywords and their token categories}
keywords = {'print': PRINT, 'if': IF}
#Se agrego If aca arriba

# one-character tokens and their token categories
smalltokens = {'=':ASSIGNOP, '(':LEFTPAREN, ')':RIGHTPAREN,
               '+':PLUS, '-':MINUS, '*':TIMES, '\n':NEWLINE, '':EOF,
               '^':POWER, '/':DIV, '>':GT, '<':LT, '[':BEGINBLOCK, ']':ENDBLOCK}



#################
# main function #
#################
def main():
   global source, outfile

   if len(sys.argv) == 3:
      try:
         infile = open(sys.argv[1], 'r')
         source = infile.read()   # read source code
      except IOError:
         print('Cannot read input file ' + sys.argv[1])
         sys.exit(1)

      try:
         outfile = open(sys.argv[2], 'w')
      except IOError:
         print('Cannot write to output file ' + sys.argv[2])
         sys.exit(1)
   else:
      print('Wrong number of command line arguments')
      print('Format: python c1.py <infile> <outfile>')
      sys.exit(1)

   if source[-1] != '\n':
      source = source + '\n'

   outfile.write('@ ' + time.strftime('%c') + '%34s' % 'YOUR NAME HERE\n')
   outfile.write('@ ' + 'Compiler    = ' + sys.argv[0] + '\n')
   outfile.write('@ ' + 'Input file  = ' + sys.argv[1] + '\n')
   outfile.write('@ ' + 'Output file = ' + sys.argv[2] + '\n')

   try:
      tokenizer()             
      # parse and and generate assembly language
      outfile.write(
         '@------------------------------------------- Assembler code\n')
      parser()
      escribirCodigo(segmentoCodigo, segmentoDatos )
   # on an error, display an error message
   # token is the token object on which the error was detected
   except RuntimeError as emsg: 
      # output slash n in place of newline
      lexeme = token.lexeme.replace('\n', '\\n')
      print('\nError on '+ "'" + lexeme + "'" + ' line ' +
         str(token.line) + ' column ' + str(token.column))
      print(emsg)         # message from RuntimeError object
      outfile.write('\nError on '+ "'" + lexeme + "'" + ' line ' +
         str(token.line) + ' column ' + str(token.column) + '\n')
      outfile.write(str(emsg) + '\n') 
   outfile.close()

####################
# Parte 1: tokenizer
####################
def tokenizer():
   global token
   curchar = ' '                       # prime curchar with space

   while True:
      # skip whitespace but not newlines
      while curchar != '\n' and curchar.isspace():
         curchar = getchar() # get next char from source program

      # construct and initialize token
      token = Token(line, column, None, '')  

      if curchar.isdigit():            # start of unsigned int?
         token.category = UNSIGNEDINT  # save category of token
         while True:
            token.lexeme += curchar    # append curchar to lexeme
            curchar = getchar()        # get next character
            if not curchar.isdigit():  # break if not a digit
               break

      elif curchar.isalpha() or curchar == '_':   # start of name?
         while True:
            token.lexeme += curchar    # append curchar to lexeme
            curchar = getchar()        # get next character
            # break if not letter, '_', or digit
            if not (curchar.isalnum() or curchar == '_'):
               break

         # determine if lexeme is a keyword or name of variable
         if token.lexeme in keywords:
            token.category = keywords[token.lexeme]
         else:
            token.category = NAME

      elif curchar == '"':  # start of string literal
         token.category = STRING
         token.lexeme += curchar  # opening "
         curchar = getchar()
         while curchar != '"' and curchar != '':
            token.lexeme += curchar
            curchar = getchar()
         if curchar == '"':
            token.lexeme += curchar  # closing "
            curchar = getchar()
         else:
            raise RuntimeError('Unterminated string literal')

      elif curchar in smalltokens:
         token.category = smalltokens[curchar]      # get category
         token.lexeme = curchar
         curchar = getchar()       # move to first char after the token

      else:                         
         token.category = ERROR    # invalid token 
         token.lexeme = curchar    # save lexeme
         raise RuntimeError('Invalid token')
      
      tokenlist.append(token)    # append token to tokens list
      if token.category == EOF:    # finished tokenizing?
         break

# getchar() gets next char from source and adjusts line and column
def getchar():
   global sourceindex, column, line, prevchar, blankline



   # check if starting a new line
   if prevchar == '\n':    # '\n' signals start of a new line
      line += 1            # increment line number                             
      column = 0           # reset column number
      blankline = True     # initialize blankline

   if sourceindex >= len(source): # at end of source code?
      column = 1                  # set EOF column to 1
      prevchar = ''               # save current char for next call
      return ''                   # null str signals end of source

   c = source[sourceindex] # get next char in the source program
   sourceindex += 1        # increment sourceindex to next character
   column += 1             # increment column number
   if not c.isspace():     # if c not whitespace then line not blank
      blankline = False    # indicate line not blank
   prevchar = c            # save current character

   # if at end of blank line, return space in place of '\n'
   if c == '\n' and blankline:
      return ' '
   else:
      return c             # return character to tokenizer()

##########################
# symbol table function  #
##########################
def enter(s, v):
   if s in symbol:
      return symbol.index(s)
   # otherwise, add s to symbol and return its index
   index = len(symbol)
   symbol.append(s)
   value.append(v)
   return index

####################
# Parte 2: Análisis Sintáctico
####################
def advance():
   global token, tokenindex 
   tokenindex += 1
   if tokenindex >= len(tokenlist):
      raise RuntimeError('Unexpected end of file')
   token = tokenlist[tokenindex]

# advances if current token is the expected token
def consume(expectedcat):
   if (token.category == expectedcat):
      advance()
   else:
     raise RuntimeError('Expecting ' + catnames[expectedcat])

# top level function of parser
def parser():
    cg_prolog()
    advance()
    program()
    cg_epilog()
    if token.category != EOF:
        raise RuntimeError('Expecting end of file')

def program():
   while token.category in [NAME, PRINT, IF]:
      stmt()

def stmt():
    simplestmt()
    if token.category == NEWLINE:
        advance()
    elif token.category == EOF:
        pass
    else:
        raise RuntimeError('Expecting NEWLINE or EOF')


def simplestmt():
   if token.category == NAME:
      assignmentstmt()
   elif token.category == PRINT:    
      printstmt()
   elif token.category == IF:
      ifstmt() 
   else:
      raise RuntimeError('Expecting statement')
   
def ifstmt():
    global tempcount
    consume(IF)

    # parte izquierda (a)
    if token.category in [UNSIGNEDINT, NAME]:
        leftindex = enter(token.lexeme, 0)
        advance()
    else:
        raise RuntimeError("Expecting left operand")

    # comparador (< o >)
    operador = token.category
    comparator()

    # parte derecha (b)
    if token.category in [UNSIGNEDINT, NAME]:
        rightindex = enter(token.lexeme, 0)
        advance()
    else:
        raise RuntimeError("Expecting right operand")

    # etiquetas unicas
    etiqueta_else = f"etq_else_{tempcount}"
    etiqueta_fin = f"etq_fin_{tempcount}"
    tempcount += 1

    # genera código condicional
    cg_if(leftindex, operador, rightindex, etiqueta_else)

    consume(BEGINBLOCK)
    consume(NEWLINE)

    simplestmt()  # cuerpo del if: una sola instrucción

    segmentoCodigo.append(f"    B {etiqueta_fin}")
    segmentoCodigo.append(f"{etiqueta_else}:")

    consume(NEWLINE)
    consume(ENDBLOCK)

    segmentoCodigo.append(f"{etiqueta_fin}:")

    if token.category == NEWLINE:
        advance()


def condition():
   if token.category in [UNSIGNEDINT, NAME]:
      advance()
   else:
      raise RuntimeError("Expecting unsigned int or name in condition")
   
   comparator()

   if token.category in [UNSIGNEDINT, NAME]:
      advance()
   else:
      raise RuntimeError("Expecting unsigned int or name in condition")
   
def comparator():
   if token.category in (LT,GT):
      advance()
   else:
      raise RuntimeError("Expecting comparator...")


def assignmentstmt():
   left = token.lexeme
   leftindex = enter(left, 0)
   advance()
   consume(ASSIGNOP)
   rightindex = expr()
   cg_assign(leftindex, rightindex)

def printstmt():
   advance()
   consume(LEFTPAREN)
   if token.category == STRING:
      lexema = token.lexeme
      index = enter(lexema, 0)
      advance()
      cg_print(index)
   else:
      index = expr()
      cg_print(index)
   consume(RIGHTPAREN)

def expr():
    left = term()
    while token.category in [PLUS, MINUS]:
        op = token.category
        advance()
        right = term()
        if op == PLUS:
            left = cg_add(left, right)
        else:
            left = cg_sub(left, right)
    return left


def term():
   left = factor()
   while token.category == TIMES:
      advance()
      right = factor()
      left = cg_mul(left, right) 
   return left

def power():
   left = factor()
   while token.category == POWER:
      advance()
      right = factor()
      temp = cg_gettemp()
      left = temp
   return left


def factor():
   if token.category == UNSIGNEDINT:
      index = enter(token.lexeme, int(token.lexeme))
      advance()
      return index
   elif token.category == NAME:
      index = enter(token.lexeme, 0)
      advance()
      return index
   elif token.category == LEFTPAREN:
      advance()
      result = expr()
      consume(RIGHTPAREN)
      return result
   else:
      raise RuntimeError('Expecting factor')


############################
# code generator functions #
############################
def cg_prolog():
    segmentoCodigo.append(".text")
    segmentoCodigo.append(".global _start")
    segmentoCodigo.append("_start:")

def cg_epilog():
    segmentoCodigo.append("fin:")
    segmentoCodigo.append("    MOV R7, #1")
    segmentoCodigo.append("    MOV R0, R4")
    segmentoCodigo.append("    SWI 0")
  
def cg_gettemp():
    global tempcount
    index = len(symbol)
    name = f"TEMP{tempcount}"
    symbol.append(name)
    value.append(0)
    tempcount += 1
    return index

  
def cg_assign(leftindex, rightindex):
    segmentoCodigo.append(f"    MOV R{leftindex}, R{rightindex}   @ {symbol[leftindex]} = {symbol[rightindex]}")




  
def cg_print(index):
    etiqueta = f"msg{index}"
    texto = symbol[index][1:-1] if symbol[index].startswith('"') else symbol[index]
    segmentoDatos.append(f'{etiqueta}: .asciz "{texto}"')
    segmentoCodigo.append(f"    LDR R0, ={etiqueta}")
    segmentoCodigo.append("    BL print_string")

  
def cg_add(leftindex, rightindex):
    temp = cg_gettemp()
    segmentoCodigo.append(f"    ADD R{temp}, R{leftindex}, R{rightindex}")
    return temp

def cg_sub(leftindex, rightindex):
    temp = cg_gettemp()
    segmentoCodigo.append(f"    SUB R{temp}, R{leftindex}, R{rightindex}")
    return temp

def cg_mul(leftindex, rightindex):
    temp = cg_gettemp()
    segmentoCodigo.append(f"    MUL R{temp}, R{leftindex}, R{rightindex}")
    return temp



def cg_neg(index):
   pass          # missing code

def cg_if(cond_izq, operador, cond_der, etiqueta_else):
    segmentoCodigo.append(f"    CMP R{cond_izq}, R{cond_der}") 

    if operador == LT:
        segmentoCodigo.append(f"    BGE {etiqueta_else}  @ si NO se cumple a < b, saltar")
    elif operador == GT:
        segmentoCodigo.append(f"    BLE {etiqueta_else}  @ si NO se cumple a > b, saltar")



def escribirCodigo(codigo, datos):
    outfile.write(".data\n")
    for linea in datos:
        outfile.write(linea + "\n")
    outfile.write("\n.text\n")
    for linea in codigo:
        outfile.write(linea + "\n")


####################
# start of program #
####################
main()
