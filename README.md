[![Rasmus Lantz — Apps & automation](assets/portfolio-preview.jpg)](https://rasmuslantz.github.io/cv/)

I build mobile apps and automate support and document workflows for small teams. I’m based in Barcelona.

[Portfolio](https://rasmuslantz.github.io/cv/) · [App library](https://rasmuslantz.github.io/cv/projects.html) · [Download my CV](https://rasmuslantz.github.io/cv/Rasmus_Lantz_CV.pdf) · [App Store](https://apps.apple.com/es/developer/rasmus-lantz/id1835161840?l=en-GB)

## Portfolio

Seven app pages tell the story behind each product, show its released features and document its engineering decisions. The galleries contain 54 product screenshots. The six new photographic backgrounds are generated illustrations. DriveSplit uses its existing campaign photo. [Five automation case studies](https://rasmuslantz.github.io/cv/automation.html) describe the original process, the steps I built and the outcome. The hardware illustration represents the type of Raspberry Pi I use. [Career](https://rasmuslantz.github.io/cv/career.html) shows my parallel roles, education, languages and technical skills.

## Maintaining the site

Edit `source/portfolio.json` for the apps, skills and experience, or `source/workflows.json` for workflow cases. Run `python3 source/build.py` to regenerate the static pages. Open `index.html` to preview them. All content, fonts and images are served locally. The featured apps advance every seven seconds. Readers can pause playback, swipe, select a project or use the keyboard. Reduced motion starts the slideshow paused. The app library, case studies and full-size screenshot links also work without JavaScript.

`source/app-store-assets.json` records the release, listing artwork and product-site media used for each app. The public CV omits my phone number.

The [portfolio symbol](favicon.svg) reinterprets a Barcelona pavement flower as four interlocking links. A [home-screen icon](assets/rasmus-lantz-rl.png) uses the same mark. The homepage cycles through actual screens from COMU, DriveSplit and OpoCentro. The [sharing card](assets/portfolio-preview.jpg) pairs a real DriveSplit screen with the supplier email workflow on an illustrated patch panel. Its editable layout is in [source/share-card.html](source/share-card.html).
