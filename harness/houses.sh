cd $HOME/w; for e in 0 1 2; do bash jobs.sh < a$e.list; bash jobs.sh < b$e.list; touch $HOME/done-seed$e; done; touch $HOME/done-houses
