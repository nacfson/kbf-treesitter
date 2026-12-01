package fixture

import (
	"context"
	"fmt"

	alias "os/exec"
)

import "strings"

func Use() { _, _, _, _ = context.Background, fmt.Println, alias.Command, strings.TrimSpace }
