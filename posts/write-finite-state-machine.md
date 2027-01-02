---
title: "Learn how to implement finite state machine"
date: "2025-03-31"
time: "10:10 AM"
description: "Representing states, transitions, events, and callbacks in a reusable state machine."
tags: ["fsm"]
---

## Ideate

The goal was a finite state machine with a few properties.

- General - can be used in any usecase
- Support state, transition rule, trigger event and most importantly callback function
- Expose clean public API
- Leave room to visualize it later with draw.io or Mermaid.

## Designing the machine {#what-i-learned}

The implementation came together in a day, after a day spent on the idea. The Go state machine article in the references did much of the heavy lifting.

The first question was how to store states and events. Go maps are a natural fit, and there are a couple of ways to lay out the data.

This is way for internal store.

```go
type state struct {
	transitions map[Event]State
}

type machine struct {
	name    string
	current State
	initial State
	states  map[State]state
	err     error
}
```

This is way for intermediate, pre proccess store.

```go
type Transition struct {
	Event Event
	Dst   State
}

type Transitions []Transition

type StateConfig struct {
	State       State
	Transitions Transitions
}

type States []StateConfig
```

It turns out that the latter is suitable for public API as it is straightforward.

To implement callbacks, instead of storing it in machines using map, we can let the state itself does that. Therefore, any state must implement these 3 methods.

```go
type State interface {
	OnEnter()
	OnExit()
	Execute()
}
```

This design uses a fixed set of callbacks. For example, it can't call X for A → B and Y for C → B. That trade-off was fine for this version.

The most important logic here are:

```go
func (m *machine) Transition(event Event) error {
	if m.err != nil {
		return m.err
	}
	next := m.getNextState(event)
	m.current.OnExit()
	m.current = next
	m.current.OnEnter()
	return nil
}

func (m *machine) getNextState(event Event) State {
	if m.err != nil {
		return nil
	}
	next, ok := m.states[m.current].transitions[event]
	if !ok {
		m.err = ErrEventDeclined
		return nil
	}
	return next
}
```

The builder pattern makes it easier to read the code that sets up a machine.

```go
type MachineBuilder struct {
	name     string
	initial  State
	states   map[State]state
	transMap map[State]map[Event]State
}

func NewMachineBuilder(name string) *MachineBuilder {
	return &MachineBuilder{
		name:     name,
		states:   make(map[State]state),
		transMap: make(map[State]map[Event]State),
	}
}

func (b *MachineBuilder) SetInitial(initial State) *MachineBuilder {
	b.initial = initial
	return b
}

func (b *MachineBuilder) AddState(add State) *MachineBuilder {
	b.states[add] = state{transitions: make(map[Event]State)}
	return b
}

func (b *MachineBuilder) AddTransition(src State, event Event, dst State) *MachineBuilder {
	if _, ok := b.transMap[src]; !ok {
		b.transMap[src] = make(map[Event]State)
	}
	b.transMap[src][event] = dst
	return b
}

func (b *MachineBuilder) Build() (Machine, error) {
	if _, ok := b.states[b.initial]; !ok {
		return nil, ErrInitialStateUndefined
	}
	for src, events := range b.transMap {
		if _, ok := b.states[src]; !ok {
			return nil, ErrStateUndefined
		}
		for event, dst := range events {
			if _, ok := b.states[dst]; !ok {
				return nil, ErrStateUndefined
			}
			b.states[src].transitions[event] = dst
		}
	}
	return &machine{
		name:    b.name,
		initial: b.initial,
		current: b.initial,
		states:  b.states,
	}, nil
}
```

The Mermaid state diagram docs took a while to get through. The result is below.

## Result

Voila, the machine works

| ![Machine works](../../assets/images/writings/fsm-flow.png) | ![Mermaid visualize](../../assets/images/writings/fsm-mermaid.png) |
| ---------------------------------------------------- | ----------------------------------------------------------- |

## Reference

- [Finite State Machines in Go -- Main reference](https://sebinbabu.com/posts/finite-state-machines-in-go/)
- [GFSM - A Simple and Fast FSM for Go](https://sysdev.me/gfsm-a-simple-and-fast-fsm-for-go/)
- [Errors are values](https://go.dev/blog/errors-are-values)
- [Golang Error Handling lesson by Rob Pike](https://jxck.hatenablog.com/entry/golang-error-handling-lesson-by-rob-pike)
- [Mermaid state diagram docs](https://mermaid.js.org/syntax/stateDiagram.html)
