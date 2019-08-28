def read_files(file_paths):
    contents = []

    for path in file_paths:
        with open(path, 'r') as f:
            contents.append(f.read())
    return contents
