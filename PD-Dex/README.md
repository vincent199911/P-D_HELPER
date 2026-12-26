# P&D Dex

A Puzzle & Dragons (Japanese server) monster and weapon finder in English, with a team builder that reads templates from screenshots. It updates itself.

## How it updates
Twice a day GitHub checks [PADDashFormation](https://github.com/Mapaler/PADDashFormation) for new data. If there is any, it rebuilds the app, checks the result and puts it online. If something looks wrong, the app that is already online stays, and GitHub emails you.

## First setup
1. Settings > Pages > Build and deployment > Source: **GitHub Actions**
2. Upload these files to the `main` branch
3. The Actions tab shows the run. When it is green, the app is at `https://YOUR-NAME.github.io/REPOSITORY-NAME/`

## Update right now
Actions > Update P&D Dex > Run workflow

## Credits
Data, Japanese text and icons: PADDashFormation, GPL-3. This project is GPL-3 too. Unofficial fan tool; Puzzle & Dragons belongs to GungHo Online Entertainment. No game pictures are stored here.
