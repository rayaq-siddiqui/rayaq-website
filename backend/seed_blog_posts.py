import blog

if __name__ == "__main__":
    for slug in blog.add_bundled_posts():
        print(f"Published /blog/{slug}")
