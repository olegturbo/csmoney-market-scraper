from url_builder import build_url
from scraper import start
from filtres import load_jsonl,clean_data,save_clear_data

def main():
    url=build_url()
    print(url)
    start(url)

    data = load_jsonl()

    clean = clean_data(data)

    save_clear_data(clean)

if __name__=="__main__":
    main()