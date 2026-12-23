// Local server behind the window: interface, data, covers and videos with an on-disk cache.
package main

import (
	"crypto/rand"
	"embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

const version = "2.3"
const rawURL = "https://raw.githubusercontent.com/gugugaga123i228-hub/claude-edits-videos/main/"

//go:embed all:assets
var assets embed.FS

var (
	dataDir  string
	addr     string
	key      string
	locks    sync.Map
	client   = &http.Client{Timeout: 4 * time.Minute}
	reCover  = regexp.MustCompile(`^c/\w+\.jpg$`)
	reVideo  = regexp.MustCompile(`^v/\d+\.mp4$`)
	reName   = regexp.MustCompile(`^[\w-][\w.-]*\.mp4$`)
	reUI     = regexp.MustCompile(`<!--ui:(\d+)-->`)
	platform = struct {
		open  func(string)
		saved func(string)
		dark  func(bool)
		show  func()
	}{func(string) {}, func(string) {}, func(bool) {}, func() {}}
)

const shim = `<script>window.Android=(()=>{const K='%s',q=(n,b,s)=>{const x=new XMLHttpRequest();x.open('POST','/_/'+n,!s);x.setRequestHeader('X-Key',K);x.onload=()=>{if(x.status>=400&&!s&&n=='download')toast('Не удалось скачать')};x.send(b||'');return s?x.responseText:''},
c=t=>{const f=()=>{const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove()};navigator.clipboard?navigator.clipboard.writeText(t).catch(f):f()};
return{open:u=>q('open',u),copy:c,share:t=>{c(t);toast('Ссылка скопирована')},tick(){},ver:()=>'%s для Windows',cache:()=>+q('cache','',1)||0,clear:()=>q('clear','',1),bars:d=>q('dark',d?'1':'0'),download:(u,n)=>q('download',n)}})()</script>`

func initServer(dir string) error {
	dataDir = dir
	if err := os.MkdirAll(filepath.Join(dir, "media"), 0o755); err != nil {
		return err
	}
	b := make([]byte, 16)
	rand.Read(b)
	key = hex.EncodeToString(b)
	return nil
}

// A fixed port keeps likes and favourites (browser storage is tied to the address).
func listen() (net.Listener, bool) {
	for p := 47823; p < 47833; p++ {
		a := fmt.Sprintf("127.0.0.1:%d", p)
		if l, err := net.Listen("tcp", a); err == nil {
			addr = a
			return l, false
		}
		c := http.Client{Timeout: time.Second}
		if r, err := c.Get("http://" + a + "/_show"); err == nil {
			t, _ := io.ReadAll(io.LimitReader(r.Body, 64))
			r.Body.Close()
			if string(t) == "claude-edits" {
				return nil, true
			}
		}
	}
	return nil, false
}

func uiVer(b []byte) int {
	if m := reUI.FindSubmatch(b); m != nil {
		n, _ := strconv.Atoi(string(m[1]))
		return n
	}
	return 0
}

func ui() []byte {
	a, _ := assets.ReadFile("assets/index.html")
	if n, err := os.ReadFile(filepath.Join(dataDir, "ui.html")); err == nil && uiVer(n) > uiVer(a) {
		a = n
	}
	s := strings.Replace(string(a), "<script>\nconst RAW", fmt.Sprintf(shim, key, version)+"<script>\nconst RAW", 1)
	return []byte(s)
}

// A newer interface from the repo is used on the next start, no reinstall needed.
func updateUI() {
	b, err := get("app/index.html", 30*time.Second)
	if err != nil || uiVer(b) == 0 || !strings.HasSuffix(strings.TrimSpace(string(b)), "</html>") || !strings.Contains(string(b), "<script>\nconst RAW") {
		return
	}
	writeAtomic(filepath.Join(dataDir, "ui.html"), b)
}

func writeAtomic(p string, b []byte) error {
	t := p + ".tmp"
	if err := os.WriteFile(t, b, 0o644); err != nil {
		return err
	}
	return os.Rename(t, p)
}

func get(path string, d time.Duration) ([]byte, error) {
	c := http.Client{Timeout: d}
	r, err := c.Get(rawURL + path)
	if err != nil {
		return nil, err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return nil, errors.New(r.Status)
	}
	return io.ReadAll(io.LimitReader(r.Body, 20<<20))
}

func jsonFile(name string) []byte {
	repo := name
	if name == "app.json" {
		repo = "app/app.json"
	}
	f := filepath.Join(dataDir, name)
	if b, err := get(repo+"?"+strconv.FormatInt(time.Now().Unix(), 10), 8*time.Second); err == nil && json.Valid(b) {
		writeAtomic(f, b)
		return b
	}
	if b, err := os.ReadFile(f); err == nil && json.Valid(b) {
		return b
	}
	b, _ := assets.ReadFile("assets/" + name)
	return b
}

func fetchTo(url, dst string) error {
	r, err := client.Get(url)
	if err != nil {
		return err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return errors.New(r.Status)
	}
	f, err := os.CreateTemp(filepath.Dir(dst), "part*.tmp")
	if err != nil {
		return err
	}
	n, err := io.Copy(f, r.Body)
	f.Close()
	if err == nil && r.ContentLength > 0 && n != r.ContentLength {
		err = io.ErrUnexpectedEOF
	}
	if err == nil {
		err = os.Rename(f.Name(), dst)
	}
	if err != nil {
		os.Remove(f.Name())
	}
	return err
}

func media(p string) (string, error) {
	f := filepath.Join(dataDir, "media", strings.ReplaceAll(p, "/", "_"))
	m, _ := locks.LoadOrStore(p, &sync.Mutex{})
	m.(*sync.Mutex).Lock()
	defer m.(*sync.Mutex).Unlock()
	if _, err := os.Stat(f); err == nil {
		now := time.Now()
		os.Chtimes(f, now, now)
		return f, nil
	}
	if err := fetchTo(rawURL+"app/"+p, f); err != nil {
		return "", err
	}
	go trim(600 << 20)
	return f, nil
}

func cacheList() (l []os.FileInfo, size int64) {
	e, _ := os.ReadDir(filepath.Join(dataDir, "media"))
	for _, x := range e {
		if i, err := x.Info(); err == nil {
			l = append(l, i)
			size += i.Size()
		}
	}
	return
}

func trim(max int64) {
	l, n := cacheList()
	sort.Slice(l, func(a, b int) bool { return l[a].ModTime().Before(l[b].ModTime()) })
	for _, i := range l {
		if n <= max {
			return
		}
		if os.Remove(filepath.Join(dataDir, "media", i.Name())) == nil {
			n -= i.Size()
		}
	}
}

func handler(w http.ResponseWriter, r *http.Request) {
	if r.Host != addr {
		http.Error(w, "", 403)
		return
	}
	h, p := w.Header(), strings.TrimPrefix(r.URL.Path, "/")
	h.Set("X-Content-Type-Options", "nosniff")
	h.Set("X-Frame-Options", "DENY")
	h.Set("Cache-Control", "no-store")
	if r.Method == "POST" {
		if r.Header.Get("X-Key") != key {
			http.Error(w, "", 403)
			return
		}
		b, _ := io.ReadAll(io.LimitReader(r.Body, 4096))
		bridge(w, p, string(b))
		return
	}
	switch {
	case p == "" || p == "index.html":
		h.Set("Content-Type", "text/html; charset=utf-8")
		w.Write(ui())
	case p == "stats.json" || p == "app.json":
		h.Set("Content-Type", "application/json; charset=utf-8")
		w.Write(jsonFile(p))
	case p == "ava.png":
		b, _ := assets.ReadFile("assets/ava.png")
		h.Set("Content-Type", "image/png")
		w.Write(b)
	case p == "_show":
		platform.show()
		io.WriteString(w, "claude-edits")
	case reCover.MatchString(p):
		h.Set("Content-Type", "image/jpeg")
		if b, err := assets.ReadFile("assets/" + p); err == nil {
			w.Write(b)
			return
		}
		serve(w, r, p)
	case reVideo.MatchString(p):
		h.Set("Content-Type", "video/mp4")
		serve(w, r, p)
	default:
		http.NotFound(w, r)
	}
}

func serve(w http.ResponseWriter, r *http.Request, p string) {
	f, err := media(p)
	if err != nil {
		http.Error(w, err.Error(), 404)
		return
	}
	http.ServeFile(w, r, f)
}

func bridge(w http.ResponseWriter, p, b string) {
	switch p {
	case "_/open":
		if strings.HasPrefix(b, "https://") {
			platform.open(b)
		}
	case "_/cache":
		_, n := cacheList()
		fmt.Fprint(w, n>>20)
	case "_/clear":
		trim(0)
	case "_/dark":
		platform.dark(b == "1")
	case "_/download":
		if !reName.MatchString(b) {
			http.Error(w, "", 400)
			return
		}
		home, _ := os.UserHomeDir()
		dir := filepath.Join(home, "Downloads")
		os.MkdirAll(dir, 0o755)
		f := filepath.Join(dir, b)
		if err := fetchTo(rawURL+"videos/"+b, f); err != nil {
			http.Error(w, err.Error(), 502)
			return
		}
		platform.saved(f)
	default:
		http.Error(w, "", 404)
	}
}
