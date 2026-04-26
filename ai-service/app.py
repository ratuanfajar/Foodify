from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
import pickle
import numpy as np

app = Flask(__name__)

#Load Dataset
df = pd.read_csv('DatasetFinalWithToken2.csv', encoding='latin-1')

with open('vectorizer2.pkl', 'rb') as file:
    vectorizer = pickle.load(file)

with open('knn_model2.pkl', 'rb') as file:
    knn_model = pickle.load(file)

X = vectorizer.fit_transform(df['Token'])
y = df['Nama_Resep']

@app.get('/')
def home():
    return "Recipe AI"

@app.route('/rekomendasi/string', methods=['POST'])
def rekomendasi_resep_string():
    # Memasukkan input
    user_input = request.get_json()
    list_of_strings = user_input['bahan']
    # bahan_1 = request.args.get('bahan_1')
    # bahan_2 = request.args.get('bahan_2')
    # bahan_3 = request.args.get('bahan_3')
    # bahan_4 = request.args.get('bahan_4')
    # bahan_5 = request.args.get('bahan_5')

    joined_string = " ".join(list_of_strings)

    # Input yang sesuai dengan data akan diambil value TF-IDFnya
    user_input_vector = vectorizer.transform([joined_string])

    # Melakukan prediksi resep dengan model k-NN
    y_pred = knn_model.predict(user_input_vector)

    # Jika indeks cocok antara Nama Resep yang ada di data aktual dengan data prediksi, maka hitung euclidean distancenya
    indeks_cocok = y[y == y_pred[0]].index
    jarak, indeks = knn_model.kneighbors(X[indeks_cocok])

    # indeks_knn = indeks_cocok.to_numpy()
    indeks_knn = indeks[0]
    # Akan dilakukan permutasi dengan tujuan menampilkan hasil yang berbeda walau bahan sama, berdasarkan nilai euclidean distance yang sama
    # np.random.shuffle(indeks_knn)
    indeks_acak = np.random.permutation(indeks_knn)

    # Memuat hasil ke resep_cocok
    # k = 5
    # resep_cocok = df.iloc[indeks_cocok[:k]]
    resep_cocok = df.iloc[indeks_acak]

    # Hasil Respons 
    response_data = []

    # Untuk indeks dan resep yang ada di reseo_cocok, tampilkan respons nama_resep, nama_bahan, cara_membuat
    for i, index in enumerate(indeks_knn):
        # df = vectorizer.iloc[index]
        nama_resep = df.loc[index, 'Nama_Resep']
        jenis_resep = df.loc[index, 'Jenis_Resep']
        similar_recipes = df[df['Nama_Resep'].str.contains(nama_resep, case=False)]
        distance = jarak[0][i]

        bahan_bahan_list = []
        cara_membuat_list = []

        exact_matches = similar_recipes[similar_recipes['Nama_Resep'] == nama_resep]

        if not exact_matches.empty:
            for idx, (_, exact_match) in enumerate(exact_matches.iterrows(), start=1):
                bahan_bahan = exact_match['Bahan_Bahan'].split('--')
                bahan_list = [ingredient.strip() for ingredient in bahan_bahan if ingredient.strip()]
                bahan_bahan_list.extend(bahan_list)

                cara_membuat = exact_match['Cara_Membuat'].split('--')
                cara_membuat_list.extend(cara_membuat)

        # Add recipe details to response_data
        recipe_dict = {
            "Nama Resep": nama_resep,
            "Jenis Resep": jenis_resep,
            "Euclidean Distance": distance,
            "Bahan-Bahan": bahan_bahan_list,
            "Cara Membuat": cara_membuat_list
        }

        response_data.append(recipe_dict)

    return jsonify(response_data)

if __name__ == '__main__':
    app.run(port=4000, debug=True)

