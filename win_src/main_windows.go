// ИИ-эдиты для Windows: a native window with the system WebView2, one .exe, nothing to install.
package main

import (
	"encoding/json"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"syscall"
	"unsafe"

	"github.com/wailsapp/go-webview2/pkg/edge"
	"github.com/wailsapp/go-webview2/webviewloader"
	"golang.org/x/sys/windows"
)

var (
	u32 = windows.NewLazySystemDLL("user32.dll")
	k32 = windows.NewLazySystemDLL("kernel32.dll")
	dwm = windows.NewLazySystemDLL("dwmapi.dll")
	g32 = windows.NewLazySystemDLL("gdi32.dll")

	hwnd uintptr
	view *edge.Chromium
)

type point struct{ X, Y int32 }
type rect struct{ L, T, R, B int32 }
type msg struct {
	Hwnd    uintptr
	Message uint32
	W, L    uintptr
	Time    uint32
	Pt      point
	Private uint32
}
type wndclass struct {
	Size, Style                        uint32
	Proc                               uintptr
	ClsExtra, WndExtra                 int32
	Instance, Icon, Cursor, Background uintptr
	Menu, Class                        *uint16
	IconSm                             uintptr
}
type placement struct {
	Length, Flags, Show uint32
	Min, Max            point
	Normal              rect
}

func u16(s string) *uint16 { p, _ := windows.UTF16PtrFromString(s); return p }
func call(n string, a ...uintptr) uintptr {
	r, _, _ := u32.NewProc(n).Call(a...)
	return r
}
func alert(s string) {
	call("MessageBoxW", 0, uintptr(unsafe.Pointer(u16(s))), uintptr(unsafe.Pointer(u16("ИИ-эдиты"))), 0x40)
}

func shell(file, args string) {
	windows.ShellExecute(0, u16("open"), u16(file), u16(args), nil, windows.SW_SHOWNORMAL)
}

func dpi() int32 {
	if p := u32.NewProc("GetDpiForSystem"); p.Find() == nil {
		r, _, _ := p.Call()
		return int32(r)
	}
	return 96
}

func placeFile() string { return filepath.Join(dataDir, "window.json") }

const wmApp = 0x8001

func proc(h, m, w, l uintptr) uintptr {
	switch uint32(m) {
	case 0x0005: // WM_SIZE
		if view != nil && view.GetController() != nil {
			if w == 1 {
				view.Hide()
			} else {
				view.Show()
				view.Resize()
			}
		}
		return 0
	case 0x0003: // WM_MOVE
		if view != nil && view.GetController() != nil {
			view.NotifyParentWindowPositionChanged()
		}
	case 0x0007: // WM_SETFOCUS
		if view != nil && view.GetController() != nil {
			view.Focus()
		}
		return 0
	case 0x0024: // WM_GETMINMAXINFO
		d := dpi()
		mm := (*[5]point)(unsafe.Pointer(l))
		mm[3] = point{380 * d / 96, 560 * d / 96}
		return 0
	case 0x02E0: // WM_DPICHANGED
		r := (*rect)(unsafe.Pointer(l))
		call("SetWindowPos", h, 0, uintptr(r.L), uintptr(r.T), uintptr(r.R-r.L), uintptr(r.B-r.T), 0x14)
		return 0
	case wmApp: // second start: bring this window forward
		if call("IsIconic", h) != 0 {
			call("ShowWindow", h, 9)
		}
		call("SetForegroundWindow", h)
		return 0
	case 0x0010: // WM_CLOSE
		pl := placement{Length: uint32(unsafe.Sizeof(placement{}))}
		if call("GetWindowPlacement", h, uintptr(unsafe.Pointer(&pl))) != 0 {
			if pl.Show == 2 {
				pl.Show = 1
			}
			if b, err := json.Marshal(pl); err == nil {
				os.WriteFile(placeFile(), b, 0o644)
			}
		}
		call("DestroyWindow", h)
		return 0
	case 0x0002: // WM_DESTROY
		call("PostQuitMessage", 0)
		return 0
	}
	return call("DefWindowProcW", h, m, w, l)
}

func createWindow() {
	inst, _, _ := k32.NewProc("GetModuleHandleW").Call(0)
	icon := call("LoadIconW", inst, 1)
	black, _, _ := g32.NewProc("CreateSolidBrush").Call(0x100F0F)
	c := wndclass{Style: 3, Proc: syscall.NewCallback(proc), Instance: inst, Icon: icon, IconSm: icon, Cursor: call("LoadCursorW", 0, 32512), Background: black, Class: u16("ClaudeEdits")}
	c.Size = uint32(unsafe.Sizeof(c))
	call("RegisterClassExW", uintptr(unsafe.Pointer(&c)))
	d := dpi()
	sw, sh := int32(call("GetSystemMetrics", 0)), int32(call("GetSystemMetrics", 1))
	w, h := min(1240*d/96, sw-40), min(800*d/96, sh-90)
	hwnd = call("CreateWindowExW", 0, uintptr(unsafe.Pointer(c.Class)), uintptr(unsafe.Pointer(u16("ИИ-эдиты"))), 0x00CF0000|0x02000000, uintptr((sw-w)/2), uintptr((sh-h)/2-20), uintptr(w), uintptr(h), 0, 0, inst, 0)
	setDark(true)
	var pl placement
	if b, err := os.ReadFile(placeFile()); err == nil && json.Unmarshal(b, &pl) == nil && pl.Length == uint32(unsafe.Sizeof(pl)) && call("MonitorFromRect", uintptr(unsafe.Pointer(&pl.Normal)), 0) != 0 {
		call("SetWindowPlacement", hwnd, uintptr(unsafe.Pointer(&pl)))
	} else {
		call("ShowWindow", hwnd, 1)
	}
	call("UpdateWindow", hwnd)
}

func setDark(on bool) {
	v := int32(0)
	if on {
		v = 1
	}
	if p := dwm.NewProc("DwmSetWindowAttribute"); p.Find() == nil {
		p.Call(hwnd, 20, uintptr(unsafe.Pointer(&v)), 4)
	}
}

// Without WebView2 the same page opens in an Edge or Chrome window.
func fallback(url string) {
	for _, d := range []string{"ProgramFiles(x86)", "ProgramFiles", "LocalAppData"} {
		for _, e := range []string{`Microsoft\Edge\Application\msedge.exe`, `Google\Chrome\Application\chrome.exe`} {
			f := filepath.Join(os.Getenv(d), e)
			if _, err := os.Stat(f); err == nil {
				if exec.Command(f, "--app="+url, "--user-data-dir="+filepath.Join(dataDir, "browser"), "--no-first-run", "--window-size=1240,800", "--autoplay-policy=no-user-gesture-required").Run() == nil {
					return
				}
			}
		}
	}
	shell(url, "")
	alert("Приложение открыто в браузере.\n\nНажми «ОК», когда закончишь, и оно выключится.")
}

func main() {
	runtime.LockOSThread()
	base := os.Getenv("LOCALAPPDATA")
	if base == "" {
		base, _ = os.UserConfigDir()
	}
	if err := initServer(filepath.Join(base, "ClaudeEdits")); err != nil {
		alert("Не получилось создать папку для данных:\n" + err.Error())
		return
	}
	platform.open = func(u string) { shell(u, "") }
	platform.saved = func(f string) {
		c := exec.Command("explorer.exe")
		c.SysProcAttr = &syscall.SysProcAttr{CmdLine: `explorer.exe /select,"` + f + `"`}
		c.Start()
	}
	platform.dark = setDark
	platform.show = func() {
		if hwnd != 0 {
			call("AllowSetForegroundWindow", ^uintptr(0))
			call("PostMessageW", hwnd, wmApp, 0, 0)
		}
	}
	l, running := listen()
	if running {
		return
	}
	if l == nil {
		alert("Не получилось запуститься: заняты все нужные порты. Перезагрузи компьютер и попробуй ещё раз.")
		return
	}
	go http.Serve(l, http.HandlerFunc(handler))
	go updateUI()
	url := "http://" + addr + "/"
	if v, err := webviewloader.GetAvailableCoreWebView2BrowserVersionString(""); err != nil || v == "" || os.Getenv("CLAUDE_EDITS_BROWSER") != "" {
		fallback(url)
		return
	}
	createWindow()
	c := edge.NewChromium()
	c.DataPath = filepath.Join(dataDir, "web")
	c.AdditionalBrowserArgs = []string{"--autoplay-policy=no-user-gesture-required"}
	c.SetErrorCallback(func(err error) {
		os.WriteFile(filepath.Join(dataDir, "error.txt"), []byte(err.Error()), 0o644)
		if view == nil { // the window part did not start: same page in the browser
			call("ShowWindow", hwnd, 0)
			fallback(url)
			os.Exit(0)
		}
	})
	if !c.Embed(hwnd) {
		return
	}
	view = c
	if s, err := c.GetSettings(); err == nil {
		s.PutAreDefaultContextMenusEnabled(false)
		s.PutAreDevToolsEnabled(false)
		s.PutIsStatusBarEnabled(false)
		s.PutIsZoomControlEnabled(true)
	}
	c.SetBackgroundColour(15, 15, 16, 255)
	c.Resize()
	c.Navigate(url)
	c.Focus()
	var m msg
	for int32(call("GetMessageW", uintptr(unsafe.Pointer(&m)), 0, 0, 0)) > 0 {
		call("TranslateMessage", uintptr(unsafe.Pointer(&m)))
		call("DispatchMessageW", uintptr(unsafe.Pointer(&m)))
	}
}
