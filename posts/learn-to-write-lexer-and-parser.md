---
title: "Learn to write simple JSON lexer and parer"
date: "2025-03-23"
time: "09:30 AM"
description: "Notes on turning JSON text into tokens with state functions, then parsing those tokens in Go."
tags: ["language"]
---

## Lexer

How does a lexer turn text into tokens? The terminology was familiar, but what happened behind the scenes was a black box. The three-part series [Writing a Lexer and Parser in Go](https://adampresley.github.io/2015/05/12/writing-a-lexer-and-parser-in-go-part-2.html) led to Rob Pike's talk on lexical scanning. That's where the idea of using state functions clicked.

The talk took six or seven viewings, with something new clicking each time. Then came the source for Go's template lexer. Being able to follow even a little of that code for the first time felt pretty good.

Each state function handles the work for its current state and returns the next function to run. That part made sense before the broader idea of how the lexer keeps track of its state did. :D

But first, we has to design our token structure. Here is one of theme

```go
type TokenType int

const (
	TOKEN_ERROR TokenType = iota
	TOKEN_EOF
	TOKEN_BEGIN_ARRAY
	TOKEN_END_ARRAY
	TOKEN_BEGIN_OBJECT
	TOKEN_END_OBJECT
	TOKEN_NAME_SEPARATOR
	TOKEN_VALUE_SEPARATOR
	TOKEN_NUMBER
	TOKEN_STRING
	TOKEN_TRUE_LITERAL
	TOKEN_FALSE_LITERAL
	TOKEN_NULL_LITERAL
)

type Token struct {
	Type   TokenType
	Lexeme string
}
```

This is the lexer.

```go
type Lexer struct {
	name        string
	input       string
	initalState lexFn
	start       int
	pos         int
	width       int
	tokens      chan Token
}
```

And here are some important functions

```go
func (l *Lexer) Run() {
	defer close(l.tokens)
	for state := l.initalState; state != nil; {
		state = state(l)
	}
}

func (l *Lexer) NextToken() Token {
	return <-l.tokens
}

func (l *Lexer) emit(t TokenType) {
	l.tokens <- Token{Type: t, Lexeme: l.input[l.start:l.pos]}
	l.start = l.pos
}
```

- `Run` is the entry point, which was called by parser to get things tokenized.
- `NextToken` takes the next token from the channel.
- `emit` will put the token the lexer has done lexing into channel.

Note that the lexer will only has 2 exported function, for which the parse will call it. The rest of its methods are unexported.

Because the json spec states that json first start by value, so our initial state will be lexValue

```go
func lexValue(l *Lexer) lexFn {
	for {
		switch {
		case strings.HasPrefix(l.posToEndInput(), BEGIN_ARRAY):
			return lexBeginArray
		case strings.HasPrefix(l.posToEndInput(), BEGIN_OBJECT):
			return lexBeginObject
		case strings.HasPrefix(l.posToEndInput(), TRUE_LITERAL):
			return lexTrueLiteral
		case strings.HasPrefix(l.posToEndInput(), FALSE_LITERAL):
			return lexFalseLiteral
		case strings.HasPrefix(l.posToEndInput(), NULL_LITERAL):
			return lexNullLiteral
		case strings.HasPrefix(l.posToEndInput(), VALUE_SEPARATOR):
			return lexValueSeparator
		case strings.HasPrefix(l.posToEndInput(), NAME_SEPARATOR):
			return lexNameSeparator
		case strings.HasPrefix(l.posToEndInput(), END_ARRAY):
			return lexEndArray
		case strings.HasPrefix(l.posToEndInput(), END_OBJECT):
			return lexEndObject
		}
		switch r := l.next(); {
		case r == EOF:
			l.emit(TOKEN_EOF)
			return nil
		case unicode.IsSpace(r):
			l.ignore()
		case r == '-' || ('0' <= r && r <= '9'):
			l.backup()
			return lexNumber
		case r == '"':
			return lexString
		default:
			return l.errorf("unexpected character: %q", r)
		}
	}
}
```

It just looks at the current input from position to end and based on the current rune (character), decide which state function to process it.

For example, if it found the current rune is `{`, the lexer expect that this must be an begin array, so it call `lexBeginArray`

```go
func lexBeginArray(l *Lexer) lexFn {
	l.pos += len(BEGIN_ARRAY)
	l.emit(TOKEN_BEGIN_ARRAY)
	return lexValue
}
```

When the lexer sees a digit, it calls `lexNumber`. This was the tricky function. GPT helped turn the JSON number grammar below into working code.

```
number = [ minus ] int [ frac ] [ exp ]

         decimal-point = %x2E       ; .

         digit1-9 = %x31-39         ; 1-9

         e = %x65 / %x45            ; e E

         exp = e [ minus / plus ] 1*DIGIT

         frac = decimal-point 1*DIGIT

int = zero / ( digit1-9 *DIGIT )

minus = %x2D               ; -

plus = %x2B                ; +

zero = %x30                ; 0
```

```go
func lexNumber(l *Lexer) lexFn {
	l.accept("-")
	digit1_9 := "123456789"
	digit0_9 := "012345678"
	if l.accept("0") {

	} else if l.accept(digit1_9) {
		l.acceptRun(digit0_9)
	} else {
		return l.errorf("bad number syntax %q", l.input[l.start:l.pos])
	}
	if l.accept(".") {
		if !l.accept(digit0_9) {
			return l.errorf("bad number syntax %q", l.input[l.start:l.pos])
		}
		l.acceptRun(digit0_9)
	}
	if l.accept("Ee") {
		l.accept("+-")
		if !l.accept(digit0_9) {
			return l.errorf("bad number syntax %q", l.input[l.start:l.pos])
		}
		l.acceptRun(digit0_9)
	}
	l.emit(TOKEN_NUMBER)
	return lexValue
}
```

The `accept` function jsut comsumes the charactor if the input has that charactor. If not, nothing happens and return false. The `acceptRun` comsumes as many as the characters from the input. If it found rune that cannot accept, it just return.

So the idea is first, comsume `-` if it has any. Then try to comsume the int part. For the optional part, we can check if it has the sign of it, like the fraction with sign `.` and the exponent with sign `Ee`. If it has, we comsume the rest if fraction or exponent. Then emit the token and return basic state.

Because everything except 6 structural characters in json is value, so we return `lexValue`.

## Parser

The parser was another sticking point. The Dragon Book, related posts, and a few GPT prompts helped get it moving.

The Dragon Book introduced recursive descent parsing, a simple top-down approach. A context-free grammar is the starting point for understanding it.

![algo](../../assets/images/writings/algo.png)

Here is the parser.

```go
type Parser struct {
	lex      *lexer.Lexer
	curToken lexer.Token
	error    error
}
```

Here is the grammar rewritten in ANTLR.

```
json: value;

value: object | array | NUMBER | STRING | TRUE | FALSE | NULL;

object: '{' (member (VALUE_SEPARATOR member)*)? '}' | '{' '}';

member: STRING NAME_SEPARATOR value;

array: '[' (value (VALUE_SEPARATOR value)*)? ']' | '[' ']';
```

Applying the algo is difficult, but yeah, this is it.

```go
func (p *Parser) parseValue() Value {
	if p.hasError() {
		return nil
	}
	switch p.curToken.Type {
	case lexer.TOKEN_BEGIN_OBJECT:
		p.nextToken()
		return p.parseObject()
	case lexer.TOKEN_BEGIN_ARRAY:
		p.nextToken()
		return p.parseArray()
	case lexer.TOKEN_STRING:
		s := String{Literal: p.curToken.Lexeme}
		p.nextToken()
		return s
	case lexer.TOKEN_NUMBER:
		v, _ := strconv.ParseFloat(p.curToken.Lexeme, 64)
		n := Number{Value: v}
		p.nextToken()
		return n
	case lexer.TOKEN_TRUE_LITERAL, lexer.TOKEN_FALSE_LITERAL:
		v, _ := strconv.ParseBool(p.curToken.Lexeme)
		b := Boolean{Value: v}
		p.nextToken()
		return b
	case lexer.TOKEN_NULL_LITERAL:
		p.nextToken()
		return Null{}
	default:
		p.error = fmt.Errorf("unexpected token: %s", p.curToken.String())
		return nil
	}
}
```

But if we look at it, we note that the function kinds of different from the algo. Because, in this case, we know exacly what to expect, we don't have to choose randomly each production rule, and the grammar for value contains many alternatives, not just one rule. (check again)

## Test

This was also a first go at testing in Go. The test functions follow the `TestXXXX` naming pattern and live in an `xxxx_test.go` file.

A table-driven test collects the cases in a table and loops over them.

Finally, we can run `go test internal/lexer/ -v`.

## Thought

The parser is incomplete, and there's plenty left to learn. I'm glad this little version works. The point is to keep having fun figuring things out.

## Reference

- [Writing a Lexer and Parser in Go](https://adampresley.github.io/2015/05/12/writing-a-lexer-and-parser-in-go-part-2.html)
- [Lexical Scanning in Go - Rob Pike](https://www.youtube.com/watch?v=HxaD_trXwRE)
- [go.dev/src/text/template/parse/lex.go](https://go.dev/src/text/template/parse/lex.go)
- [Building a JSON Parser and Query Tool with Go](https://medium.com/@bradford_hamilton/building-a-json-parser-and-query-tool-with-go-8790beee239a)
- [Function Types in Go (golang)](https://jordanorelli.com/post/42369331748/function-types-in-go-golang)
