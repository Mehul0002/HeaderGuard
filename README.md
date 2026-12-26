# HeaderGuard

HeaderGuard is a simple tool that checks the security of your website.

## What it checks

- HTTPS is used or not
- How many days are left on the SSL certificate
- Five important security headers
- Cookies without Secure or HttpOnly flags

## What you need

- Python 3.10 or newer
- Git
- Internet connection

## How to use it

### Step 1: Install

Open your terminal and run:

```
pip install git+https://github.com/Mehul0002/HeaderGuard.git
```

### Step 2: Check your website

```
headerguard https://your-site.com
```

If the command is not found, run:

```
python -m headerguard https://your-site.com
```

### Step 3: Read the result

- `[OK]` means it is good.
- `[MISSING]` means you should add it. A fix is shown below it.
- `[WARNING]` means you should look at it.

The score is out of 100. Each header gives 20 points.

### Step 4: Fix and check again

Add the missing headers in your server or hosting settings. Then run the command again.

## Run the tests

Download the project, open its folder and run:

```
python -m unittest discover tests
```

## Please note

- Only check websites that you own or have permission to test.
- The score checks only if a header exists, not if its value is strong.
- A score of 100 does not mean the website is fully secure.
