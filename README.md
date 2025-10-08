# Inpost Demand Tracker
_and maybe later demand predictor_
* The nearest inpost locker to me is seemingly always full when I visit
* I want to avoid the busiest times to visit, when are they?
* Inpost provides an indication of locker availability for small/medium/large lockers, but not any numbers
* Unofficial API here: https://github.com/timrogers/inpost/tree/main
* Scope:
	- [X] Scrape availability of nearby lockers every 5 mins
	- [X] Store data in a database (MongoDB?)
	- [ ] Figure out times of day when lockers are busiest/when they are empty
	- [ ] If I can gather enough data, try to predict this? I expect simple profiles will be enough
