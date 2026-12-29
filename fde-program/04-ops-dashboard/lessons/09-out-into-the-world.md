# Lesson 4.9: Out into the world

*Reading: 12 minutes. You need: lesson 4.8.*

"It works on my computer" is worth nothing to Arjun. He needs an address that he can open in Bhiwandi.

## From your code to a few files

```bash
npm run build
```

```text
dist/index.html                   0.45 kB
dist/assets/index-DMrSWDlu.css    9.02 kB │ gzip:  2.87 kB
dist/assets/index-Dt4GwW0n.js   275.88 kB │ gzip: 85.92 kB
```

That is all: three files. No server program, nothing that can crash. They belong into a **bucket** in S3, and in front of it stands **CloudFront**, a network of hundreds of places all over the world. Arjun gets the files from the nearest one, for example in Mumbai.

![One address for files and API](../images/cloudfront.png)

## Names with a fingerprint

Look at the name: `index-Dt4GwW0n.js`. The letters are calculated from the content. Change one line, and the file has a new name. From this follows a beautiful rule:

| File | How long may the browser keep it? | Why |
|---|---|---|
| `assets/index-Dt4GwW0n.js` | one year | this name will never have another content |
| `index.html` | ask every time (`no-cache`) | it says which files are the current ones |

So the page opens at once the second time, and still nobody ever sees an old version.

The order of uploading matters: **first the new files, then `index.html`.** The other way round, for some seconds the page points to files that are not there yet. And the old files stay for a while, for people who still have the page open. You know this thought: data first, manifest last.

## One address, no trouble with CORS

The page comes from `https://d123.cloudfront.net`, the API from another machine. A browser does not simply let a page talk to a foreign address. This protection is called **same-origin policy**, and the exceptions (**CORS**) have cost many people a weekend.

We avoid the question. CloudFront looks at the beginning of the address:

- `/api/*` goes to the server from Module 3
- everything else comes from the bucket

For the browser there is only **one** address. In development, Vite does the same trick on your computer.

## Close the doors

- **The bucket is private.** Only this one CloudFront may read it. Nobody can go around it.
- **The firewall of the server** lets in only the addresses of CloudFront. AWS keeps this list up to date for us.
- **HTTPS always.** A password never travels in the open.
- **A strict note for the browser**, the *Content Security Policy*:

```text
default-src 'self'; object-src 'none'; frame-ancestors 'none'; ...
```

It says: load scripts only from our own address. If somebody manages to smuggle a script into the name of a product, the browser does not run it. A second wall, in case the first one has a hole.

One honest weakness remains: between CloudFront and our small server the data travels without encryption, because the server has no certificate of its own. For a lab this is fine. In Module 13 you put it on the list of the security review, with the ways to close it.

## What does it cost?

For a dashboard like this: nothing. CloudFront gives away one terabyte and ten million requests per month, and the bucket holds a third of a megabyte. The only thing that costs money is the small server from Module 3.

## Try it

After lab 4.4, open the page in the browser, press F12, and look at *Network*:

1. Load the page twice. Which file says `304` or is asked for again, and which one comes "from disk cache"?
2. Look at the headers of `index.html`. Find `content-security-policy` and `cache-control`.

## What goes wrong

- **`index.html` is kept for a day.** You publish a repair, and half of the people still have the mistake tomorrow.
- **A key in the JavaScript.** Everything in `dist/` is public. `grep` for your secrets before you publish.
- **The bucket is public "for the moment".** Moments like that last for years.

## Remember

- Files with a fingerprint live for ever, `index.html` is always asked for.
- Upload the new files first and the pointer last.
- One address for page and API saves you the whole CORS story.

## Check yourself

**1. Why may the browser keep `index-Dt4GwW0n.js` for a year?**

<details>
<summary>Answer</summary>

The name belongs to the content. New content gets a new name, so the old file can never be wrong.

</details>

**2. You upload `index.html` first. What does a visitor see in the next second?**

<details>
<summary>Answer</summary>

Perhaps a white page. The new `index.html` points to a file that has not arrived yet.

</details>

**3. The browser says "blocked by CORS policy". What does that mean, in simple words?**

<details>
<summary>Answer</summary>

The page wants to talk to another address, and that address has not said that this page may do it. With one common address for both, the question does not come up.

</details>

You have finished the lessons. Go on with the [labs](../labs/) and then the [project](../project/README.md).
